"""
news_project URL Configuration
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('news.urls')),
    path('api/', include(('api.urls', 'api'), namespace='api')),
]
