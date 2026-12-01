import os
from unittest.mock import patch

import pytest


@pytest.fixture(scope='session', autouse=True)
def playwright_sync_django_fixtures():
    # Playwright's synchronous API runs an event loop on the fixture thread.
    # ORM fixtures here execute sequentially; live HTTP requests use Django's
    # separate server thread. This exception is confined to browser tests.
    with patch.dict(os.environ, {'DJANGO_ALLOW_ASYNC_UNSAFE': 'true'}):
        yield


@pytest.fixture
def home(db):
    # Transactional browser tests flush migration data between cases. Build
    # their own CMS tree; integration tests separately verify the seeded tree.
    from wagtail.models import Collection, Locale, Page, Site
    from website.models import WebPage

    if not Collection.objects.exists():
        Collection.add_root(name='Root')
    site = Site.objects.filter(is_default_site=True).first()
    if site is None:
        locale, _ = Locale.objects.get_or_create(language_code='en-gb')
        root = Page.add_root(instance=Page(title='Root', slug='root', locale=locale))
        homepage = root.add_child(instance=WebPage(title='Home', slug='home', locale=locale))
        site = Site.objects.create(hostname='localhost', site_name='Live Life', root_page=homepage, is_default_site=True)
    else:
        site.hostname = 'localhost'
        site.save()
    return site.root_page.specific
