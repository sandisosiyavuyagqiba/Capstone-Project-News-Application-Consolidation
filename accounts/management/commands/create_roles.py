"""Create the Reader, Editor, and Journalist groups and their permissions.

Readers can view articles and newsletters. Editors can view, update, and
delete them. Journalists can create, view, update, and delete them. Run
``python manage.py create_roles`` after applying migrations.
"""

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.contrib.contenttypes.models import ContentType

from news.models import Article, Newsletter


class Command(BaseCommand):
    """Create or update the three application roles and their permissions."""

    help = 'Create the Reader, Editor, and Journalist groups with their permissions.'

    def handle(self, *args, **options):
        """Create the groups and assign their article/newsletter permissions."""
        article_ct = ContentType.objects.get_for_model(Article)
        newsletter_ct = ContentType.objects.get_for_model(Newsletter)

        def perms_for(content_type, codenames):
            return Permission.objects.filter(
                content_type=content_type, codename__in=codenames
            )

        role_permission_map = {
            'Reader': {
                article_ct: ['view_article'],
                newsletter_ct: ['view_newsletter'],
            },
            'Editor': {
                article_ct: ['view_article', 'change_article', 'delete_article'],
                newsletter_ct: ['view_newsletter', 'change_newsletter', 'delete_newsletter'],
            },
            'Journalist': {
                article_ct: ['add_article', 'view_article', 'change_article', 'delete_article'],
                newsletter_ct: ['add_newsletter', 'view_newsletter', 'change_newsletter', 'delete_newsletter'],
            },
        }

        for group_name, ct_codenames in role_permission_map.items():
            group, created = Group.objects.get_or_create(name=group_name)
            group.permissions.clear()
            for content_type, codenames in ct_codenames.items():
                group.permissions.add(*perms_for(content_type, codenames))
            status = 'Created' if created else 'Updated'
            self.stdout.write(self.style.SUCCESS(f'{status} group "{group_name}" with permissions.'))

        self.stdout.write(self.style.SUCCESS('Roles are set up.'))
