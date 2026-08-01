# Capstone Project - News Application

A Django news platform where independent journalists and curated publishers
publish articles and newsletters, editors review and approve submissions,
and readers subscribe to the publishers/journalists they follow.

## Apps

| App        | Responsibility |
|------------|----------------|
| `accounts` | Custom `CustomUser` model (role + subscriptions), role→group syncing |
| `news`     | `Publisher`, `Article`, `Newsletter` models, editor-facing views/templates, approval signal |
| `api`      | DRF serializers/viewsets/permissions for the public REST API + the internal `/api/approved/` log |

## Data model

- **CustomUser** — `role` (`reader` / `editor` / `journalist`), plus reader-only
  `subscriptions_publishers` (M2M → Publisher) and `subscriptions_journalists`
  (M2M → self). A journalist's authored content is exposed via reverse
  relations (`user.articles_authored`, `user.newsletters_authored`) rather
  than duplicated fields. Fields that don't apply to the user's current role
  are cleared automatically by a `post_save` signal (`accounts/signals.py`).
- **Publisher** — `editors` and `journalists` (both M2M, since staff can work
  across multiple publications).
- **Article** — `title`, `content`, `author` (FK, nullable), `publisher` (FK,
  nullable), `created_at`, `approved`. Must have an author or a publisher
  (enforced in `Article.clean()`).
- **Newsletter** — `title`, `description`, `created_at`, `author` (FK), and a
  M2M to `Article`.

## Roles & permissions

Run `python manage.py create_roles` after migrating to create the `Reader`,
`Editor`, and `Journalist` groups with the model permissions described in the
brief. A user's group membership is kept in sync with their `role` field
automatically.

| Role       | Articles & Newsletters |
|------------|-------------------------|
| Reader     | view only |
| Editor     | view, update, delete |
| Journalist | create, view, update, delete |

## Approval workflow (Option 1 — Django Signals)

`news/signals.py` uses `pre_save`/`post_save` on `Article` to detect the
`approved` False → True transition. When that happens it:

1. Emails the article to subscribers of the journalist and/or publisher.
2. POSTs the article to our own `/api/approved/` endpoint using `requests`,
   simulating external syndication while staying inside the project.

Both actions are best-effort — failures are logged, not raised, so the
approval itself always succeeds.

## REST API

Base path: `/api/`

| Method | Path | Who |
|--------|------|-----|
| POST | `/api/token/` | anyone (returns an auth token) |
| GET | `/api/articles/` | any authenticated user — approved articles |
| GET | `/api/articles/subscribed/` | reader — only their subscribed content |
| GET | `/api/articles/<id>/` | any authenticated user |
| POST | `/api/articles/` | journalists only |
| PUT/PATCH | `/api/articles/<id>/` | editors, or the authoring journalist |
| DELETE | `/api/articles/<id>/` | editors, or the authoring journalist |
| POST | `/api/articles/<id>/approve/` | editors only |
| GET/POST | `/api/newsletters/` | view: anyone; create: journalists |
| GET | `/api/publishers/` | any authenticated user |
| GET/POST | `/api/approved/` | GET requires auth; POST is used internally by the approval signal |

Authentication is DRF token auth (`Authorization: Token <key>`).

## Getting started

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Database (MariaDB)

Create a database and user in MariaDB, then set the matching environment
variables (or edit `news_project/settings.py` directly):

```sql
CREATE DATABASE news_application CHARACTER SET utf8mb4;
CREATE USER 'news_user'@'localhost' IDENTIFIED BY 'change-me';
GRANT ALL PRIVILEGES ON news_application.* TO 'news_user'@'localhost';
FLUSH PRIVILEGES;
```

```bash
export DB_NAME=news_application
export DB_USER=news_user
export DB_PASSWORD=change-me
export DB_HOST=localhost
```

### Migrate & set up roles

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py create_roles
python manage.py createsuperuser
```

### Run

```bash
python manage.py runserver
```

## Using the web application

1. Visit `http://127.0.0.1:8000/register/` to create an account.
2. Choose **Reader**, **Editor**, or **Journalist**. The user's custom role
   automatically places them in the matching Django group.
3. Log in at `http://127.0.0.1:8000/login/`.
4. Readers can view approved articles and newsletters. Journalists can create
   articles and newsletters. Editors can open **Pending Approval** to approve
   submitted articles.

The registration form checks for duplicate email addresses and Django checks
that both password entries match before creating a user.

### Test

```bash
python manage.py test
```

## Notes

- `EMAIL_BACKEND` defaults to the console backend for local development —
  approval emails print to the terminal instead of actually sending. Set
  `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` plus the
  `EMAIL_HOST*` variables to send real emails.
- `SITE_BASE_URL` controls where the approval signal POSTs the approved
  article (defaults to `http://127.0.0.1:8000`).
