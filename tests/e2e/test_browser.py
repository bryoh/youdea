import re

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]


def test_homepage_and_search_work_without_javascript_errors(live_server, home, page, browser_errors):
    response = page.goto(live_server.url)
    assert response.status == 200
    expect(page).to_have_title('Home — Live Life')
    assert page.locator('link[href*="bootstrap"]').count() > 0
    assert page.request.get(live_server.url + '/static/website/css/custom.css').status == 200
    page.goto(live_server.url + '/search/?s=podcast')
    expect(page.get_by_role('heading', name='Search for “podcast”', exact=True)).to_be_visible()


def test_editor_can_log_in_create_and_publish_page(live_server, home, admin_user, page, browser_errors):
    page.goto(live_server.url + '/admin/')
    page.get_by_label('Username').fill('editor')
    page.locator('input[name=password]').fill('test-password-123')
    page.get_by_role('button', name='Sign in').click()
    expect(page.get_by_role('heading', name='Live Life', exact=True)).to_be_visible()
    page.goto(f'{live_server.url}/admin/pages/add/website/webpage/{home.pk}/')
    page.get_by_role('textbox', name=re.compile(r'^Title')).fill('Browser published page')
    page.get_by_role('tab', name='SEO', exact=True).click()
    page.locator('#id_slug').fill('browser-published-page')
    page.get_by_role('button', name='More actions', exact=True).click()
    page.get_by_role('button', name='Publish', exact=True).click()
    # Publishing submits asynchronously; wait for the CMS redirect before
    # leaving the editor so the next navigation cannot cancel the save.
    expect(page).to_have_url(re.compile(r'/admin/pages/\d+/(?:\?.*)?$'))
    page.goto(live_server.url + '/browser-published-page/')
    expect(page.get_by_role('heading', name='Browser published page', exact=True)).to_be_visible()


def test_audio_plays_after_user_selection(live_server, podcast_page, page, browser_errors):
    page.goto(live_server.url + '/podcast/')
    player = page.locator('[data-episode-player]')
    audio = player.locator('audio')
    assert audio.get_attribute('src') is None
    button = player.get_by_role('button', name='First episode')
    button.click()
    expect(button).to_have_attribute('aria-pressed', 'true')
    expect(player.locator('[data-status]')).to_have_text('Playing: First episode')
    page.wait_for_function('document.querySelector("audio").currentTime > 0')
    audio.evaluate('(audio) => audio.pause()')
    expect(player.locator('[data-status]')).to_have_text('Paused: First episode')
    player.get_by_role('link', name='Show notes').click()
    expect(page.get_by_role('heading', name='Show notes', exact=True)).to_be_visible()


def test_empty_and_multiple_playlists_are_independent(live_server, home, episode_media, page, browser_errors):
    from website.models import WebPage

    home.add_child(instance=WebPage(
        title='Playlists', slug='playlists', body=[
            ('episode', {'episodes': []}),
            ('episode', {'episodes': [{'showno': 1, 'showmedia': episode_media}]}),
            ('episode', {'episodes': [{'showno': 2, 'showmedia': episode_media}]}),
        ],
    ))
    page.goto(live_server.url + '/playlists/')
    players = page.locator('[data-episode-player]')
    expect(players.nth(0)).to_contain_text('No episodes yet.')
    players.nth(1).get_by_role('button', name='First episode').click()
    expect(players.nth(1).locator('[data-status]')).to_have_text('Playing: First episode')
    expect(players.nth(2).get_by_role('button', name='First episode')).to_have_attribute('aria-pressed', 'false')
    assert players.nth(2).locator('audio').get_attribute('src') is None
