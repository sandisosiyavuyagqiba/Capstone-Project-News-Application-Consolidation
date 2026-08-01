"""
Core content models: Publisher, Article, Newsletter.

Normalisation notes:
- Publisher <-> editors/journalists is many-to-many (an editor/journalist
  can work with more than one publication, a publication has many staff).
- An Article belongs to at most one Publisher (nullable) OR is fully
  independent (publisher = None), and always has exactly one author.
- Newsletter <-> Article is many-to-many (a curated collection of
  articles); a newsletter always has exactly one author.
"""

from django.conf import settings
from django.db import models


class Publisher(models.Model):
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    editors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='editor_publishers',
        limit_choices_to={'role': 'editor'},
    )
    journalists = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='journalist_publishers',
        limit_choices_to={'role': 'journalist'},
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Article(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles_authored',
        limit_choices_to={'role': 'journalist'},
    )
    # An article may optionally belong to a publisher. If it is null, the
    # article is an independent piece authored solely by the journalist.
    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='articles',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(
        default=False,
        help_text='Set to True once an editor has approved the article for publishing.'
    )

    class Meta:
        ordering = ['-created_at']
        permissions = []  # default add/change/delete/view are sufficient

    def __str__(self):
        return self.title

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.author is None and self.publisher is None:
            raise ValidationError(
                'An article must be associated with either a journalist or a publisher.'
            )


class Newsletter(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='newsletters_authored',
        limit_choices_to={'role': 'journalist'},
    )
    articles = models.ManyToManyField(Article, blank=True, related_name='newsletters')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
