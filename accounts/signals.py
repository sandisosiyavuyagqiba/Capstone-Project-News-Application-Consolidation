"""
Keeps a user's Group membership in sync with their `role` field, and
enforces that role-irrelevant fields are cleared out.

Groups (Reader / Editor / Journalist) are created with their permissions by
the `create_roles` management command - run it once after migrating:

    python manage.py create_roles
"""

from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import CustomUser

ROLE_GROUP_NAMES = {
    CustomUser.Role.READER: 'Reader',
    CustomUser.Role.EDITOR: 'Editor',
    CustomUser.Role.JOURNALIST: 'Journalist',
}


@receiver(post_save, sender=CustomUser)
def sync_role_group_and_fields(sender, instance, created, **kwargs):
    """
    Whenever a CustomUser is saved:
      1. Put them in the Group matching their role, and remove them from
         the other role groups (a user should only ever be in one).
      2. Clear out fields that don't apply to their current role.
    """
    target_group_name = ROLE_GROUP_NAMES.get(instance.role)
    if target_group_name:
        group, _ = Group.objects.get_or_create(name=target_group_name)
        instance.groups.add(group)

        other_group_names = [
            name for name in ROLE_GROUP_NAMES.values() if name != target_group_name
        ]
        stale_groups = Group.objects.filter(name__in=other_group_names)
        instance.groups.remove(*stale_groups)

    # Clearing M2M / reverse relations requires a PK, which we now have.
    instance.clear_irrelevant_role_fields()
