"""Forms used by journalists to create news content."""

from django import forms

from news.models import Article, Newsletter


class ArticleForm(forms.ModelForm):
    """Collect the title, content, and optional publisher for an article."""

    class Meta:
        model = Article
        fields = ['title', 'content', 'publisher']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
        }


class NewsletterForm(forms.ModelForm):
    """Collect a newsletter's details and the articles it includes."""

    class Meta:
        model = Newsletter
        fields = ['title', 'description', 'articles']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'articles': forms.CheckboxSelectMultiple(),
        }
