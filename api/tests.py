"""
Automated unit tests for the News Application's RESTful API.

Run with:
    python manage.py test api

Covers:
- Authenticated access per role (reader / editor / journalist).
- Readers can only retrieve their subscribed content via /articles/subscribed/.
- Journalists can create articles; other roles cannot.
- Editors can approve and delete; journalists can only delete their own.
- Newsletters behave correctly (create/list).
- The approval signal fires the email + /api/approved/ POST (mocked).

Both successful and failed (403/401) requests are exercised throughout.
"""

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from news.models import Article, Publisher, Newsletter
from api.models import ApprovedArticleLog

User = get_user_model()


class BaseAPITestCase(APITestCase):
    """Sets up one user per role, plus a publisher and a couple of articles."""

    def setUp(self):
        self.reader = User.objects.create_user(
            username='reader1', password='pw12345', email='reader1@example.com', role='reader'
        )
        self.editor = User.objects.create_user(
            username='editor1', password='pw12345', email='editor1@example.com', role='editor'
        )
        self.journalist = User.objects.create_user(
            username='journo1', password='pw12345', email='journo1@example.com', role='journalist'
        )
        self.other_journalist = User.objects.create_user(
            username='journo2', password='pw12345', email='journo2@example.com', role='journalist'
        )

        self.publisher = Publisher.objects.create(name='Daily Example')
        self.publisher.journalists.add(self.journalist)

        self.approved_article = Article.objects.create(
            title='Approved piece',
            content='Already approved content.',
            author=self.journalist,
            publisher=self.publisher,
            approved=True,
        )
        self.pending_article = Article.objects.create(
            title='Pending piece',
            content='Awaiting review.',
            author=self.other_journalist,
            approved=False,
        )

    def auth_as(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')


class AuthenticationTests(BaseAPITestCase):

    def test_unauthenticated_request_is_rejected(self):
        url = reverse('api:article-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_login_returns_token(self):
        url = reverse('api:api-token-auth')
        response = self.client.post(url, {'username': 'reader1', 'password': 'pw12345'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_authenticated_reader_can_list_approved_articles(self):
        self.auth_as(self.reader)
        response = self.client.get(reverse('api:article-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [a['title'] for a in response.data['results']] if 'results' in response.data else [a['title'] for a in response.data]
        self.assertIn('Approved piece', titles)
        self.assertNotIn('Pending piece', titles)


class SubscribedFeedTests(BaseAPITestCase):

    def test_reader_only_sees_subscribed_content(self):
        # Reader is not yet subscribed to anything -> empty feed.
        self.auth_as(self.reader)
        response = self.client.get('/api/articles/subscribed/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(len(results), 0)

        # Subscribe to the publisher -> the approved article now appears.
        self.reader.subscriptions_publishers.add(self.publisher)
        response = self.client.get('/api/articles/subscribed/')
        results = response.data['results'] if 'results' in response.data else response.data
        titles = [a['title'] for a in results]
        self.assertIn('Approved piece', titles)

    def test_reader_subscribed_to_journalist_sees_their_articles(self):
        self.reader.subscriptions_journalists.add(self.journalist)
        self.auth_as(self.reader)
        response = self.client.get('/api/articles/subscribed/')
        results = response.data['results'] if 'results' in response.data else response.data
        titles = [a['title'] for a in results]
        self.assertIn('Approved piece', titles)


class ArticleCreateTests(BaseAPITestCase):

    def test_journalist_can_create_article(self):
        self.auth_as(self.journalist)
        response = self.client.post(reverse('api:article-list'), {
            'title': 'Brand new article',
            'content': 'Fresh off the press.',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created = Article.objects.get(title='Brand new article')
        self.assertEqual(created.author, self.journalist)
        self.assertFalse(created.approved)

    def test_reader_cannot_create_article(self):
        self.auth_as(self.reader)
        response = self.client.post(reverse('api:article-list'), {
            'title': 'Should fail',
            'content': 'Readers cannot post.',
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_editor_cannot_create_article(self):
        self.auth_as(self.editor)
        response = self.client.post(reverse('api:article-list'), {
            'title': 'Should also fail',
            'content': 'Editors approve, they do not author.',
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class ArticleApproveDeleteTests(BaseAPITestCase):

    def test_editor_can_delete_any_article(self):
        self.auth_as(self.editor)
        url = reverse('api:article-detail', args=[self.pending_article.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Article.objects.filter(pk=self.pending_article.pk).exists())

    def test_journalist_cannot_delete_others_article(self):
        self.auth_as(self.journalist)  # article authored by other_journalist
        url = reverse('api:article-detail', args=[self.pending_article.pk])
        response = self.client.delete(url)
        self.assertIn(response.status_code, (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND))

    def test_journalist_can_delete_own_article(self):
        self.auth_as(self.other_journalist)
        url = reverse('api:article-detail', args=[self.pending_article.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    @patch('news.signals._post_to_internal_api')
    @patch('news.signals._email_subscribers')
    def test_editor_can_approve_article(self, mock_email, mock_post):
        self.auth_as(self.editor)
        url = reverse('api:article-approve', args=[self.pending_article.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.pending_article.refresh_from_db()
        self.assertTrue(self.pending_article.approved)
        mock_email.assert_called_once()
        mock_post.assert_called_once()

    def test_reader_cannot_approve_article(self):
        self.auth_as(self.reader)
        url = reverse('api:article-approve', args=[self.pending_article.pk])
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class NewsletterTests(BaseAPITestCase):

    def test_journalist_can_create_newsletter(self):
        self.auth_as(self.journalist)
        response = self.client.post(reverse('api:newsletter-list'), {
            'title': 'Weekly Roundup',
            'description': 'Top stories.',
            'articles': [self.approved_article.pk],
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        newsletter = Newsletter.objects.get(title='Weekly Roundup')
        self.assertEqual(newsletter.author, self.journalist)
        self.assertIn(self.approved_article, newsletter.articles.all())

    def test_reader_can_list_but_not_create_newsletter(self):
        self.auth_as(self.reader)
        list_response = self.client.get(reverse('api:newsletter-list'))
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)

        create_response = self.client.post(reverse('api:newsletter-list'), {
            'title': 'Should fail', 'description': 'x',
        })
        self.assertEqual(create_response.status_code, status.HTTP_403_FORBIDDEN)


class ApprovalSignalTests(BaseAPITestCase):
    """
    Exercises the real (non-view) approval flow: saving an article with
    approved=True should trigger the post_save signal, which emails
    subscribers and POSTs to /api/approved/.
    """

    def test_approving_sends_email_to_subscribers(self):
        self.reader.subscriptions_journalists.add(self.other_journalist)

        with patch('news.signals._post_to_internal_api') as mock_post:
            self.pending_article.approved = True
            self.pending_article.save()
            mock_post.assert_called_once()

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.reader.email, mail.outbox[0].to)

    def test_saving_already_approved_article_does_not_refire_signal(self):
        with patch('news.signals._email_subscribers') as mock_email, \
             patch('news.signals._post_to_internal_api') as mock_post:
            self.approved_article.title = 'Approved piece (edited)'
            self.approved_article.save()
            mock_email.assert_not_called()
            mock_post.assert_not_called()

    def test_approved_log_endpoint_accepts_post_without_auth(self):
        """The signal's internal POST call has no user token."""
        url = reverse('api:approved-article-log')
        response = self.client.post(url, {
            'article_id': self.approved_article.pk,
            'title': self.approved_article.title,
            'author': self.journalist.username,
            'publisher': self.publisher.name,
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ApprovedArticleLog.objects.count(), 1)

    def test_approved_log_endpoint_requires_auth_for_get(self):
        url = reverse('api:approved-article-log')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
