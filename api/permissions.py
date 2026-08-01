"""
Role-based permission classes for the RESTful API.

These check the authenticated user's `role` field directly (rather than
Django model permissions) so the API's access rules read exactly like the
brief: "Only allow journalists to POST", "Only editors can approve",
"Readers can only view".
"""

from rest_framework import permissions


class IsJournalist(permissions.BasePermission):
    """Allow access only to authenticated journalists."""

    message = 'Only journalists may perform this action.'

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_journalist())


class IsEditor(permissions.BasePermission):
    """Allow access only to authenticated editors."""

    message = 'Only editors may perform this action.'

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_editor())


class IsEditorOrJournalist(permissions.BasePermission):
    """Allow access only to authenticated editors or journalists."""

    message = 'Only editors or journalists may perform this action.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.is_editor() or user.is_journalist()))


class ArticlePermission(permissions.BasePermission):
    """
    - SAFE methods (GET/HEAD/OPTIONS): any authenticated user (readers,
      editors, journalists) can view.
    - POST (create): journalists only.
    - PUT/PATCH (update): editors or journalists.
    - DELETE: editors or journalists.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False

        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method == 'POST':
            return request.user.is_journalist()
        if request.method in ('PUT', 'PATCH', 'DELETE'):
            return request.user.is_editor() or request.user.is_journalist()
        return False

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method in ('PUT', 'PATCH', 'DELETE'):
            # Editors can act on any article; journalists only their own.
            if request.user.is_editor():
                return True
            if request.user.is_journalist():
                return obj.author_id == request.user.id
        return False
