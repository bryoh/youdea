# Youdea / Live Life

A podcast and publishing website built with Django 5.2 LTS, Wagtail 7.0 LTS and Wagtail CRX 6. Editors can manage pages, articles, forms and audio episodes through the CMS.

## Run locally

Use **Python 3.12**. SQLite, local file storage and console email work without external services, credentials, Node.js or a Sass build.

From the repository root:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app/manage.py migrate
python app/manage.py createsuperuser
python app/manage.py runserver
```

On Windows, activate with `.venv\Scripts\activate` instead. On systems where Python 3.12 is named `python3`, use that executable to create the environment.

Open <http://localhost:8000/> for the site and <http://localhost:8000/admin/> for the CMS. Log in with the superuser you just created. The fresh database contains a Home page; edit it in **Pages** to add content. Content and uploads remain in `app/db.sqlite3` and `app/media/`, both ignored by Git. Stop the server with Ctrl+C and restart it with the last command.

The first homepage has no content until you edit it. Templates, Bootstrap and CSS are bundled locally; no external CDN is required.

## Run with Docker

With Docker Engine and Compose installed:

```sh
docker compose up --build
# In a second terminal:
docker compose exec app python manage.py createsuperuser
```

Use the same URLs as above. The container applies committed migrations and collects static assets automatically. The bind mount preserves the SQLite database and uploads on your machine. The image runs as user ID 1000; if your host uses a different ID, set the Compose service’s `user` to your UID and GID so the mounted files remain writable. `docker compose down` stops the app. If port 8000 is occupied, change the host side of the port mapping (for example `8001:8000`).

The local Compose configuration uses SQLite. PostgreSQL is optional; a database server and Redis are not needed for development.

## Tests

```sh
source .venv/bin/activate
python -m pip install -r requirements-dev.txt

# Unit and integration tests (including replaying the real migrations)
pytest -m 'not e2e' --cov=website --cov=streams --cov-report=term-missing

# Install the browser once, then run browser tests against an isolated live server
python -m playwright install chromium
pytest -m e2e --browser chromium

# Everything
pytest
```

On a minimal Linux installation, use `python -m playwright install --with-deps chromium` to install browser system dependencies (this can require administrator access).

Tests use a separate SQLite database and temporary media directory. They never use your development database or uploads. Unit tests cover episode validation, escaping and block registration. Integration tests cover migrations, page types, drafts, search, login and form submissions. Browser tests exercise public pages, CMS login and publishing, and real audio playback after a user click. Audio fixtures are generated locally.

For browser failure artifacts:

```sh
pytest -m e2e --tracing retain-on-failure --screenshot only-on-failure
python -m playwright show-trace test-results/<test-directory>/trace.zip
```

GitHub Actions runs system checks, checks for missing migrations, and runs both test suites, uploading browser failure artifacts.

## Editing the site

- `app/website/models.py`: page types and their StreamFields.
- `app/streams/blocks.py`: episode playlist block; retains the original content field names.
- `app/streams/templates/streams/episodes_block.html`: accessible playlist markup and show-note links.
- `app/website/static/website/js/audio.js`: independent players, explicit user selection and playback status.
- `app/website/static/website/css/custom.css`: project styles; the CMS supplies Bootstrap 5 and theme assets.
- `app/website/templates/`: project template overrides.
- `tests/`: unit, integration and browser tests.

After changing a model, create and commit its migrations:

```sh
python app/manage.py makemigrations
python app/manage.py migrate
python app/manage.py check
```

Startup only applies existing migrations. It never generates migrations or creates an account with a default password.

## Configuration and deployment

Development defaults to `app.settings.dev`. Local overrides can live in the ignored `app/app/settings/local_settings.py`. Environment variables are read from the process; `.env` files are **not** loaded automatically.

| Variable | Purpose |
| --- | --- |
| `DJANGO_SETTINGS_MODULE` | `app.settings.dev` locally; `app.settings.production` when deploying |
| `SECRET_KEY` | Required private random key for production |
| `ALLOWED_HOSTS` | Required comma-separated domains in production |
| `BASE_URL` | Public URL for CMS links, e.g. `https://www.youdea.co.uk` |
| `DATABASE_URL` | Optional connection URL, e.g. `postgresql://user:password@host:5432/youdea` |
| `DBENGINE`, `DBNAME`, `DBUSER`, `DBPASS`, `DBHOST`, `DBPORT` | Legacy database variables; `DATABASE_URL` takes precedence |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` | SMTP delivery in production |
| `DEFAULT_FROM_EMAIL` | Sender address for production email |

Production uses WhiteNoise for collected static assets and requires HTTPS for session and CSRF cookies. Run `python app/manage.py collectstatic --noinput` during the build, apply migrations before serving, and run Gunicorn from the repository root:

```sh
gunicorn --chdir app app.wsgi:application --bind 0.0.0.0:8000
```

Set the production environment variables before running these commands. Uploaded media needs a persistent `app/media/` volume and a web server or storage service that serves `/media/`; WhiteNoise serves only static assets. The old automatic S3, Redis/Celery and Google Analytics integrations have been removed from settings. Configure storage explicitly if deploying with those services. Heroku's filesystem is ephemeral, so persistent external media storage must be configured before using uploads there.

### Existing databases

Back up the database and media before upgrading a deployed installation. The original three website migrations remain in place, with updated Wagtail import paths and locale-aware homepage creation for fresh installs. Migration `0004` aligns the project fields with the newer CMS. Do not delete migration records or recreate an existing database.

This is a large framework upgrade from the 2021 stack. Fresh SQLite setup is tested; a copy of your existing production database and content must also be verified in staging. Review the upstream [CRX upgrade notes](https://docs.coderedcorp.com/wagtail-crx/releases/v1.0.0.html) and [Wagtail upgrade guidance](https://docs.wagtail.org/en/stable/releases/upgrading.html) for a staged upgrade of a live legacy site.

### Dependencies

`requirements.in` contains direct runtime requirements; `requirements.txt` pins the resolved dependency tree. The equivalent development files add test tools. The files under `app/` forward to the root requirements so both installation entry points use the same versions.

To update dependencies intentionally:

```sh
pip-compile --upgrade --strip-extras --output-file=requirements.txt requirements.in
pip-compile --upgrade --strip-extras --output-file=requirements-dev.txt requirements-dev.in
python -m pip install -r requirements-dev.txt
python -m pip check
pytest
```

See [REVIEW.md](REVIEW.md) for the review of the last two commits and the startup issues addressed by this update.
