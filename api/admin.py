from django.contrib import admin

from api.models import ApprovedArticleLog


@admin.register(ApprovedArticleLog)
class ApprovedArticleLogAdmin(admin.ModelAdmin):
    list_display = ('title', 'article_id', 'author', 'publisher', 'logged_at')
    readonly_fields = ('logged_at',)
