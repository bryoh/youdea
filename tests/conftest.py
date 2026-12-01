import io
import wave
from datetime import date

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from wagtail.models import Site
from wagtailmedia.models import Media

from website.models import WebPage


@pytest.fixture(autouse=True)
def isolated_media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / 'media'
    settings.STORAGES = {
        'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
        'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
    }


@pytest.fixture
def home(db):
    site = Site.objects.get(is_default_site=True)
    site.hostname = 'localhost'
    site.save()
    return site.root_page.specific


@pytest.fixture
def admin_user(db, django_user_model):
    return django_user_model.objects.create_superuser('editor', 'editor@example.com', 'test-password-123')


@pytest.fixture
def audio_file():
    # Real, valid audio for browser playback; no external media services needed.
    output = io.BytesIO()
    with wave.open(output, 'wb') as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(b'\x00\x00' * 8000 * 10)
    return SimpleUploadedFile('episode.wav', output.getvalue(), content_type='audio/wav')


@pytest.fixture
def episode_media(db, audio_file):
    return Media.objects.create(title='First episode', file=audio_file, type='audio', duration=10)


@pytest.fixture
def podcast_page(home, episode_media):
    notes = home.add_child(instance=WebPage(title='Show notes', slug='show-notes'))
    podcast = home.add_child(instance=WebPage(
        title='Podcast', slug='podcast',
        body=[('episode', {'episodes': [{
            'showno': 1,
            'showmedia': episode_media,
            'showdate': date(2026, 1, 2),
            'shownotes': notes,
        }]})],
    ))
    podcast.save_revision().publish()
    return podcast


@pytest.fixture
def browser_errors(page):
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    yield errors
    assert not errors, f'Uncaught browser errors: {errors}'
