from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from api.views import ArticleViewSet, NewsletterViewSet, PublisherViewSet, ApprovedArticleLogView

app_name = 'api'

router = DefaultRouter()
router.register('articles', ArticleViewSet, basename='article')
router.register('newsletters', NewsletterViewSet, basename='newsletter')
router.register('publishers', PublisherViewSet, basename='publisher')

urlpatterns = [
    # Token auth login: POST {"username": ..., "password": ...} -> {"token": ...}
    path('token/', obtain_auth_token, name='api-token-auth'),

    # Internal "external syndication" log written to by the approval signal.
    path('approved/', ApprovedArticleLogView.as_view(), name='approved-article-log'),

    # Login/Logout to the browsable API
    path('auth/', include('rest_framework.urls')),
    
    path('', include(router.urls)),
]
