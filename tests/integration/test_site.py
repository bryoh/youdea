import pytest
from wagtail.models import Site
from wagtail.contrib.forms.models import FormSubmission

from streams.blocks import EpisodeBlock
from wagtail.blocks import StructBlockValidationError
from wagtailmedia.models import Media
from website.models import ArticleIndexPage, ArticlePage, FormPage, FormPageField, WebPage

pytestmark = pytest.mark.django_db


def test_migrations_create_a_published_home_page(home, client):
    assert isinstance(home, WebPage)
    assert home.live
    assert home.depth == 2
    assert Site.objects.filter(is_default_site=True).count() == 1
    response = client.get('/')
    assert response.status_code == 200
    assert b'Home' in response.content
    assert b'website/js/audio.js' in response.content


@pytest.mark.parametrize('url', ['/search/', '/search/?s=podcast', '/admin/login/', '/robots.txt', '/sitemap.xml'])
def test_public_routes_render(client, url):
    assert client.get(url).status_code == 200


def test_unknown_page_returns_404(client):
    assert client.get('/does-not-exist/').status_code == 404


def test_admin_requires_login(client):
    response = client.get('/admin/')
    assert response.status_code == 302
    assert '/admin/login/' in response.url


def test_editor_can_log_in_and_open_dashboard(client, admin_user):
    response = client.post('/admin/login/', {'username': 'editor', 'password': 'test-password-123'}, follow=True)
    assert response.status_code == 200
    assert response.wsgi_request.user == admin_user
    assert response.resolver_match.url_name == 'wagtailadmin_home'


def test_invalid_login_is_rejected(client, admin_user):
    response = client.post('/admin/login/', {'username': 'editor', 'password': 'wrong'})
    assert response.status_code == 200
    assert not response.wsgi_request.user.is_authenticated


def test_episode_page_round_trip(podcast_page, episode_media, client):
    page = WebPage.objects.get(pk=podcast_page.pk)
    episode = page.body[0].value['episodes'][0]
    assert episode['showmedia'] == episode_media
    response = client.get('/podcast/')
    assert response.status_code == 200
    assert b'First episode' in response.content
    assert b'2 Jan 2026' in response.content
    assert b'/show-notes/' in response.content
    assert episode_media.file.url.encode() in response.content


def test_draft_page_is_not_public(home, client):
    draft = home.add_child(instance=WebPage(title='Secret draft', slug='secret-draft', live=False))
    draft.save_revision()
    assert client.get('/secret-draft/').status_code == 404


def test_article_under_article_index_renders(home, client):
    index = home.add_child(instance=ArticleIndexPage(title='News', slug='news'))
    article = index.add_child(instance=ArticlePage(title='Launch news', slug='launch-news'))
    article.save_revision().publish()
    assert client.get('/news/').status_code == 200
    response = client.get('/news/launch-news/')
    assert response.status_code == 200
    assert b'Launch news' in response.content
    assert not ArticlePage.can_create_at(home)
    assert ArticlePage.can_create_at(index)


def test_form_submission_is_saved(home, client):
    form = home.add_child(instance=FormPage(title='Contact', slug='contact', to_address=''))
    FormPageField.objects.create(page=form, label='Your name', field_type='singleline', required=True, sort_order=0)
    response = client.get('/contact/')
    assert response.status_code == 200
    field_name = form.get_form_fields().first().clean_name
    response = client.post('/contact/', {field_name: 'A listener'})
    assert response.status_code == 200
    submission = FormSubmission.objects.get(page=form)
    assert 'A listener' in str(submission.form_data)


def test_required_form_field_rejects_empty_submission(home, client):
    form = home.add_child(instance=FormPage(title='Contact', slug='contact', to_address=''))
    FormPageField.objects.create(page=form, label='Your name', field_type='singleline', required=True, sort_order=0)
    response = client.post('/contact/', {})
    assert response.status_code == 200
    assert FormSubmission.objects.filter(page=form).count() == 0
    assert b'This field is required' in response.content


def test_episode_accepts_audio_without_optional_date_or_notes(episode_media):
    item = EpisodeBlock().child_blocks['episodes'].child_block
    value = item.to_python({'showno': 1, 'showmedia': episode_media.pk})
    cleaned = item.clean(value)
    assert cleaned['showmedia'] == episode_media
    assert cleaned['showdate'] is None
    assert cleaned['shownotes'] is None


def test_episode_rejects_video(db, audio_file):
    video = Media.objects.create(title='Video', file=audio_file, type='video')
    item = EpisodeBlock().child_blocks['episodes'].child_block
    value = item.to_python({'showno': 1, 'showmedia': video.pk})
    with pytest.raises(StructBlockValidationError) as error:
        item.clean(value)
    assert 'showmedia' in error.value.block_errors
