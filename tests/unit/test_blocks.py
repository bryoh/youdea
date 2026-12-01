from types import SimpleNamespace

import pytest
from wagtail.blocks import StructBlockValidationError
from coderedcms.blocks import CONTENT_STREAMBLOCKS, LAYOUT_STREAMBLOCKS

from streams.blocks import EpisodeBlock
from website.models import ArticlePage, ArticleIndexPage, WebPage


def test_cms_block_registries_are_not_modified():
    assert 'episode' not in dict(CONTENT_STREAMBLOCKS)
    assert 'episode' not in dict(LAYOUT_STREAMBLOCKS)


@pytest.mark.parametrize('model', [ArticlePage, ArticleIndexPage, WebPage])
def test_pages_offer_an_episode_block(model):
    block = model._meta.get_field('body').stream_block.child_blocks['episode']
    assert isinstance(block, EpisodeBlock)


def test_episode_requires_number_and_audio():
    item = EpisodeBlock().child_blocks['episodes'].child_block
    with pytest.raises(StructBlockValidationError) as error:
        item.clean(item.to_python({'showno': None, 'showmedia': None}))
    assert set(error.value.block_errors) == {'showno', 'showmedia'}


def test_empty_playlist_has_a_useful_message():
    html = EpisodeBlock().render(EpisodeBlock().to_python({'episodes': []}))
    assert 'No episodes yet.' in html
    assert 'data-episode-src' not in html


def test_deleted_media_is_skipped():
    html = EpisodeBlock().render({'episodes': [{'showno': 1, 'showmedia': None}]})
    assert 'data-episode-src' not in html


def test_episode_titles_and_urls_are_escaped():
    media = SimpleNamespace(
        title='<script>alert(1)</script>',
        file=SimpleNamespace(url='/media/episode.wav?x="bad"'),
        duration=10,
    )
    html = EpisodeBlock().render({'episodes': [{'showno': 1, 'showmedia': media}]})
    assert '<script>' not in html
    assert '&lt;script&gt;' in html
    assert '&quot;bad&quot;' in html
