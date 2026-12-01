FROM python:3.12-slim
LABEL maintainer="bryoh@users.noreply.github.com"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt
RUN useradd --create-home --uid 1000 youdea && chown youdea:youdea /app
COPY --chown=youdea:youdea app/ /app/
USER youdea
EXPOSE 8000
ENTRYPOINT ["sh", "/app/on-container-start.sh"]
CMD ["gunicorn", "app.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2"]
