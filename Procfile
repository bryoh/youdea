release: python app/manage.py migrate --noinput
web: gunicorn --chdir app app.wsgi:application --bind 0.0.0.0:$PORT
