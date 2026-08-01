"""
Custom user model for the News Application.

A user is assigned exactly one role: reader, editor, or journalist.
The group the user belongs to (and therefore their permissions) is derived
from this role - see accounts/signals.py.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):

    class Role(models.TextChoices):
        READER = 'reader', 'Reader'
        EDITOR = 'editor', 'Editor'
        JOURNALIST = 'journalist', 'Journalist'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.READER,
        help_text='Determines which group/permissions the user is given.'
    )

    # --- Reader-only fields --------------------------------------------
    # A reader can subscribe to whole publishers and/or individual
    # journalists. Both are many-to-many because a reader can subscribe to
    # more than one, and a publisher/journalist can have many subscribers.
    subscriptions_publishers = models.ManyToManyField(
        'news.Publisher',
        blank=True,
        related_name='subscribers',
        help_text='Publishers this reader is subscribed to.'
    )
    subscriptions_journalists = models.ManyToManyField(
        'self',
        symmetrical=False,
        blank=True,
        related_name='journalist_subscribers',
        limit_choices_to={'role': Role.JOURNALIST},
        help_text='Independent journalists this reader is subscribed to.'
    )

    # Note: Journalist-only "fields" (articles/newsletters they have
    # published independently) are intentionally NOT duplicated here as
    # separate attributes. They already exist as reverse relations from
    # news.Article.author and news.Newsletter.author (see related_name
    # 'articles_authored' / 'newsletters_authored' on those models).
    # Exposing them as `user.articles_authored.all()` avoids storing the
    # same information twice. See clear_irrelevant_role_fields() below for
    # how the "set to None for the other role" requirement is honoured.

    def is_reader(self):
        return self.role == self.Role.READER

    def is_editor(self):
        return self.role == self.Role.EDITOR

    def is_journalist(self):
        return self.role == self.Role.JOURNALIST

    def clear_irrelevant_role_fields(self):
        """
        Enforce: reader-only fields are cleared for non-readers, and
        journalist-only content (independently authored articles/newsletters)
        is disassociated from a user who is no longer a journalist.

        Must be called after the instance has a primary key (i.e. after
        save()), because ManyToMany relations require one. This is wired
        up automatically via the post_save signal in accounts/signals.py.
        """
        if self.pk is None:
            return

        if self.role != self.Role.READER:
            # Not a reader any more (or never was) -> no subscriptions.
            self.subscriptions_publishers.clear()
            self.subscriptions_journalists.clear()

        if self.role != self.Role.JOURNALIST:
            # Not a journalist -> detach independently authored content
            # rather than deleting it outright; reassignment is left to an
            # editor. We null out the author FK on their articles/newsletters.
            self.articles_authored.update(author=None)
            self.newsletters_authored.update(author=None)

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'
