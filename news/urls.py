from django.contrib.auth import views as auth_views
from django.urls import path

from news import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='news/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('', views.ArticleListView.as_view(), name='article-list'),
    path('articles/new/', views.ArticleCreateView.as_view(), name='article-create'),
    path('articles/<int:pk>/', views.ArticleDetailView.as_view(), name='article-detail'),
    path('articles/<int:pk>/edit/', views.ArticleUpdateView.as_view(), name='article-update'),
    path('articles/<int:pk>/delete/', views.ArticleDeleteView.as_view(), name='article-delete'),

    path('editor/pending/', views.pending_articles, name='pending-articles'),
    path('editor/approve/<int:pk>/', views.approve_article, name='approve-article'),

    path('newsletters/', views.NewsletterListView.as_view(), name='newsletter-list'),
    path('newsletters/new/', views.NewsletterCreateView.as_view(), name='newsletter-create'),
]
