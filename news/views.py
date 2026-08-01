"""
Front-end views for the News Application.

Access control:
- Anyone logged in can view approved articles and newsletters (Reader
  permission set).
- Journalists can create articles/newsletters (Journalist permission set).
- Editors review the pending queue and approve/reject articles, and can
  update/delete articles and newsletters (Editor permission set).

Django's built-in permission system (`user.has_perm(...)`) is used
throughout rather than checking `role` directly, since permissions are what
was actually assigned to each group in `create_roles`.
"""

from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

from news.forms import ArticleForm, NewsletterForm
from news.models import Article, Newsletter


class ArticleListView(LoginRequiredMixin, ListView):
    """All readers, editors, and journalists can view approved articles."""
    model = Article
    template_name = 'news/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        return Article.objects.filter(approved=True).select_related('author', 'publisher')


class ArticleDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Article
    template_name = 'news/article_detail.html'
    context_object_name = 'article'
    permission_required = 'news.view_article'


class ArticleCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Only journalists have the news.add_article permission."""
    model = Article
    form_class = ArticleForm
    template_name = 'news/article_form.html'
    permission_required = 'news.add_article'
    success_url = reverse_lazy('article-list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class ArticleUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Editors and journalists (via news.change_article) can update."""
    model = Article
    form_class = ArticleForm
    template_name = 'news/article_form.html'
    permission_required = 'news.change_article'
    success_url = reverse_lazy('article-list')


class ArticleDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Article
    template_name = 'news/article_confirm_delete.html'
    permission_required = 'news.delete_article'
    success_url = reverse_lazy('article-list')


@login_required
@permission_required('news.change_article', raise_exception=True)
def pending_articles(request):
    """Editor queue: articles awaiting approval."""
    articles = Article.objects.filter(approved=False).select_related('author', 'publisher')
    return render(request, 'news/pending_articles.html', {'articles': articles})


@login_required
@permission_required('news.change_article', raise_exception=True)
def approve_article(request, pk):
    """
    Editor approves a pending article. Saving with approved=True triggers
    the post_save signal in news/signals.py, which emails subscribers and
    logs the article to /api/approved/.
    """
    article = get_object_or_404(Article, pk=pk)
    if request.method == 'POST':
        article.approved = True
        article.save()
        return redirect('pending-articles')
    return render(request, 'news/approve_confirm.html', {'article': article})


class NewsletterListView(LoginRequiredMixin, ListView):
    model = Newsletter
    template_name = 'news/newsletter_list.html'
    context_object_name = 'newsletters'
    paginate_by = 10

    def get_queryset(self):
        return Newsletter.objects.select_related('author').prefetch_related('articles')


class NewsletterCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Newsletter
    form_class = NewsletterForm
    template_name = 'news/newsletter_form.html'
    permission_required = 'news.add_newsletter'
    success_url = reverse_lazy('newsletter-list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)
