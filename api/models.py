from django.db import models


class ApprovedArticleLog(models.Model):
    """
    Every time an article is approved, news/signals.py POSTs its details
    here (via /api/approved/). This simulates syndicating the article to
    an external service while keeping everything inside the project.
    """
    article_id = models.IntegerField()
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=150, blank=True, null=True)
    publisher = models.CharField(max_length=150, blank=True, null=True)
    logged_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-logged_at']

    def __str__(self):
        return f'{self.title} (article #{self.article_id})'
