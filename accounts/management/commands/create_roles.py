"""
Creates the Reader, Editor, and Journalist groups and assigns them the
model-level permissions described in the project brief:

    Reader     - can only view articles and newsletters
    Editor     - can view, update, and delete articles and newsletters
    Journalist - can create, view, update, and delete articles and
                 newsletters

Run once after migrating:

    python manage.py create_roles
"""

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.contrib.contenttypes.models import ContentType

from news.models import Article, Newsletter


class Command(BaseCommand):
    help = 'Create the Reader, Editor, and Journalist groups with their permissions.'

    def handle(self, *args, **options):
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
