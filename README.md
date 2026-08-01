# News Application

The News Application is a Django platform for journalists, editors, and
readers. Journalists create articles and newsletters, editors approve content,
and readers view approved content and subscribe to publishers or journalists.

## Requirements

- Python 3.12 or later
- MariaDB for normal local development
- Docker Desktop for the container version

## Local Setup With a Virtual Environment

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configure MariaDB

Create a MariaDB database and user, then create a local `.env` file in the
project root. Do not commit this file.

```text
DJANGO_SECRET_KEY=replace-this-with-your-own-secret-key
DJANGO_DEBUG=True
DB_NAME=news_application
DB_USER=news_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=3306
```

Run the database migrations and create the application groups:

```bash
python manage.py migrate
python manage.py create_roles
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in a browser.

## Run With Docker

The Docker container uses SQLite so it can run without a separate MariaDB
container. The normal local setup above continues to use MariaDB.

```bash
docker build -t news-application .
docker run --rm -p 8000:8000 --env DJANGO_SECRET_KEY=replace-this-with-your-own-secret-key news-application
```

Open `http://127.0.0.1:8000/` in a browser. Docker runs migrations and creates
the Reader, Editor, and Journalist groups when the container starts.

## Tests

Run the automated test suite from an activated virtual environment:

```bash
python manage.py test
```

## Build Documentation

Sphinx reads the docstrings in the Django project and creates the HTML
documentation.

### Windows PowerShell

```powershell
cd docs
.\make.bat clean
.\make.bat html
start .\_build\html\index.html
```

### macOS or Linux

```bash
cd docs
make clean
make html
open _build/html/index.html
```

## Roles

- **Reader:** views approved articles and newsletters.
- **Journalist:** creates articles and newsletters.
- **Editor:** reviews, approves, updates, and deletes content.
