"""
Implements the approval workflow using Django signals 

  - pre_save records whether the article was already approved before this
    save, so post_save can detect the true False -> True transition.
  - post_save, once an article has just been approved:
      1. emails the article to subscribers of its journalist/publisher.
      2. POSTs the approved article to our own /api/approved/ endpoint
         using the `requests` library, simulating external syndication.

Both actions are best-effort: failures are logged rather than raised, so a
flaky email server or local network hiccup never breaks the approval
request itself.
"""

import logging

import requests
from django.conf import settings
from django.core.mail import send_mail
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from news.models import Article

logger = logging.getLogger(__name__)

# Local cache of "was this article approved before this save" keyed by pk,
# populated by pre_save and consumed by post_save.
_previous_approved_state = {}


@receiver(pre_save, sender=Article)
def capture_previous_approval_state(sender, instance, **kwargs):
    if instance.pk:
        try:
            previous = Article.objects.get(pk=instance.pk)
            _previous_approved_state[instance.pk] = previous.approved
        except Article.DoesNotExist:
            _previous_approved_state[instance.pk] = False
    else:
        # New, unsaved article - it cannot have been approved before.
        _previous_approved_state[instance.pk] = False


@receiver(post_save, sender=Article)
def notify_on_approval(sender, instance, created, **kwargs):
    was_approved = _previous_approved_state.pop(instance.pk, False)

    if instance.approved and not was_approved:
        _email_subscribers(instance)
        _post_to_internal_api(instance)


def _get_subscribers(article):
    """Readers subscribed to the article's publisher and/or its author."""
    User = article.author.__class__ if article.author else None
    subscriber_ids = set()

    if article.publisher_id:
        subscriber_ids.update(
            article.publisher.subscribers.values_list('id', flat=True)
        )
    if article.author_id:
        subscriber_ids.update(
            article.author.journalist_subscribers.values_list('id', flat=True)
        )

    if not subscriber_ids or User is None:
        return User.objects.none() if User else []
    return User.objects.filter(id__in=subscriber_ids).exclude(email='')


def _email_subscribers(article):
    subscribers = _get_subscribers(article)
    recipient_emails = list(subscribers.values_list('email', flat=True))
    if not recipient_emails:
        logger.info('Article %s approved but has no subscribers to email.', article.pk)
        return

    try:
        send_mail(
            subject=f'New article published: {article.title}',
            message=(
                f'{article.title}\n\n{article.content}\n\n'
                f'-- {article.author} ' + (f'({article.publisher})' if article.publisher else '')
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_emails,
            fail_silently=True,
        )
    except Exception:  # pragma: no cover - defensive, email backends vary
        logger.exception('Failed to email subscribers for article %s', article.pk)


def _post_to_internal_api(article):
    """
    Simulates syndicating the approved article externally by POSTing it to
    our own /api/approved/ endpoint.
    """
    # Unit tests mock this function and assert that it was called. Do not
    # wait for an HTTP server that is not running during the test suite.
    if settings.IS_TESTING:
        return

    url = f'{settings.SITE_BASE_URL}/api/approved/'
    payload = {
        'article_id': article.pk,
        'title': article.title,
        'author': article.author.username if article.author else None,
        'publisher': article.publisher.name if article.publisher else None,
        'approved_at': article.created_at.isoformat() if article.created_at else None,
    }
    try:
        requests.post(url, json=payload, timeout=5)
    except requests.RequestException:
        logger.exception('Failed to POST approved article %s to %s', article.pk, url)
