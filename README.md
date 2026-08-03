# News Application

The News Application is a Django platform for journalists, editors, and
readers. Journalists create articles and newsletters, editors approve content,
and readers view approved content and subscribe to publishers or journalists.

## Requirements

- Python 3.12 or later
- MariaDB for normal local development
- Docker Desktop for the container version

## Clone the Project

Open PowerShell or a terminal in the folder where you want to keep the
project. Clone the public repository, then enter the new project folder. The
repository name uses hyphens, so the folder name does not contain spaces.

```powershell
git clone https://github.com/sandisosiyavuyagqiba/Capstone-Project-News-Application-Consolidation.git
cd Capstone-Project-News-Application-Consolidation
```

## Local Setup With a Virtual Environment

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Configure MariaDB

Make sure MariaDB is running. In a terminal, open the MariaDB client and enter
the MariaDB root password when prompted:

```bash
mysql -u root -p
```

At the MariaDB prompt, create the database and the database user. Replace
`replace-with-your-mariadb-password` with a password you choose and remember.

```sql
CREATE DATABASE news_application;
CREATE USER 'news_user'@'localhost' IDENTIFIED BY 'replace-with-your-mariadb-password';
GRANT ALL PRIVILEGES ON news_application.* TO 'news_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

Create your private `.env` file from the safe template in the project root:

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

### macOS or Linux

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder values. In particular, make
`DB_PASSWORD` exactly match the password used in the `CREATE USER` command.
Do not commit `.env`; it is excluded by `.gitignore` because it contains
private credentials. The project reads these values automatically through
`load_dotenv()` in `news_project/settings.py`, so do not edit `settings.py` or
set separate environment variables for the normal MariaDB setup.

```text
DJANGO_SECRET_KEY=replace-this-with-your-own-secret-key
DJANGO_DEBUG=True
DB_NAME=news_application
DB_USER=news_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=3306
```

## Run the Application

Run the database migrations and create the application groups:

```bash
python manage.py migrate
python manage.py create_roles
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in a browser.

Newly registered users are logged in automatically. A normal login also opens
the template-based approved-articles page rather than a Django REST Framework
API page.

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
```

## Roles

- **Reader:** views approved articles and newsletters.
- **Journalist:** creates articles and newsletters.
- **Editor:** reviews, approves, updates, and deletes content.
