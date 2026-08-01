Application Overview
====================

The News Application has three user roles:

* Readers view approved articles and newsletters.
* Journalists create articles and newsletters.
* Editors approve, update, and delete content.

The project has three main Django apps:

* ``accounts`` manages the custom user model and registration.
* ``news`` manages publishers, articles, newsletters, and website views.
* ``api`` provides the REST API and role-based API permissions.
