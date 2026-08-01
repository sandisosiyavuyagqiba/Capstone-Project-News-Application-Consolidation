"""Tests for the public registration flow and custom user role setup."""

from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser


class RegistrationTests(TestCase):
    """Checks that users can register and receive the chosen role group."""

    def test_registration_page_is_available(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create an account')

    def test_journalist_registration_creates_custom_user_and_group(self):
        response = self.client.post(reverse('register'), {
            'username': 'news_writer',
            'email': 'writer@example.com',
            'role': CustomUser.Role.JOURNALIST,
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })

        user = CustomUser.objects.get(username='news_writer')

        self.assertRedirects(response, reverse('login'))
        self.assertEqual(user.role, CustomUser.Role.JOURNALIST)
        self.assertTrue(user.groups.filter(name='Journalist').exists())
        self.assertEqual(user.subscriptions_publishers.count(), 0)
        self.assertEqual(user.subscriptions_journalists.count(), 0)
        self.assertTrue(Group.objects.filter(name='Journalist').exists())
