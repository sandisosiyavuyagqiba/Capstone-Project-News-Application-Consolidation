from django.db.models import Q
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny, BasePermission
from rest_framework.response import Response

from news.models import Article, Newsletter, Publisher
from api.models import ApprovedArticleLog
from api.permissions import ArticlePermission, IsEditor
from api.serializers import (
    ArticleSerializer, NewsletterSerializer, PublisherSerializer,
    ApprovedArticleLogSerializer,
)


class ArticleViewSet(viewsets.ModelViewSet):
    """
    GET    /api/articles/              -> all approved articles
    GET    /api/articles/subscribed/   -> approved articles from the
                                           reader's subscribed
                                           publishers/journalists
    GET    /api/articles/<id>/         -> a single article
    POST   /api/articles/              -> create (journalists only)
    PUT    /api/articles/<id>/         -> update (editors/journalists)
    DELETE /api/articles/<id>/         -> delete (editors/journalists)
    """
    serializer_class = ArticleSerializer
    permission_classes = [ArticlePermission]

    def get_queryset(self):
        user = self.request.user
        base = Article.objects.select_related('author', 'publisher')

        if self.action in ('update', 'partial_update', 'destroy', 'approve'):
            # Editors can reach every article; journalists only their own.
            if user.is_authenticated and user.is_journalist() and not user.is_editor():
                return base.filter(author=user)
            return base

        # list / retrieve / create default to the public, approved feed.
        return base.filter(approved=True)

    @action(detail=False, methods=['get'], url_path='subscribed')
    def subscribed(self, request):
        """Articles from publishers/journalists the current reader follows."""
        user = request.user
        subscribed_publishers = user.subscriptions_publishers.all()
        subscribed_journalists = user.subscriptions_journalists.all()

        articles = Article.objects.filter(
            Q(publisher__in=subscribed_publishers) | Q(author__in=subscribed_journalists),
            approved=True,
        ).select_related('author', 'publisher').distinct()

        page = self.paginate_queryset(articles)
        serializer = self.get_serializer(page if page is not None else articles, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsEditor])
    def approve(self, request, pk=None):
        """
        Convenience endpoint for editors to approve an article via the API
        (equivalent to the editor-approval view in news/views.py). Saving
        with approved=True fires the same post_save signal that emails
        subscribers and logs to /api/approved/.
        """
        article = self.get_object()
        article.approved = True
        article.save()
        return Response(ArticleSerializer(article).data, status=status.HTTP_200_OK)


class NewsletterViewSet(viewsets.ModelViewSet):
    serializer_class = NewsletterSerializer
    permission_classes = [ArticlePermission]  # same role rules apply

    def get_queryset(self):
        return Newsletter.objects.select_related('author').prefetch_related('articles')


class PublisherViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    permission_classes = [IsAuthenticated]


class AllowAnyOnCreate(BasePermission):
    """
    POST is triggered server-side by news/signals.py (an internal call,
    not an end user), so it doesn't carry a user token; GET (browsing the
    log) still requires authentication.
    """

    def has_permission(self, request, view):
        if request.method == 'POST':
            return True
        return bool(request.user and request.user.is_authenticated)


class ApprovedArticleLogView(generics.ListCreateAPIView):
    """
    The internal 'external syndication' endpoint described in the brief.

    POST is called automatically by news/signals.py whenever an editor
    approves an article. GET lets anyone authenticated inspect the log,
    which is handy for demoing/verifying the integration works.
    """
    queryset = ApprovedArticleLog.objects.all()
    serializer_class = ApprovedArticleLogSerializer
    permission_classes = [AllowAnyOnCreate]
