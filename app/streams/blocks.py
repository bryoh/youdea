from wagtail import blocks
from wagtailmedia.blocks import AudioChooserBlock


class EpisodeBlock(blocks.StructBlock):
    """A playlist of uploaded episodes, retaining existing StreamField keys."""

    episodes = blocks.ListBlock(blocks.StructBlock([
        ('showno', blocks.FloatBlock(required=True, help_text='Track Number')),
        ('showmedia', AudioChooserBlock(required=True, help_text='Upload/Choose audio file')),
        ('showdate', blocks.DateBlock(required=False, help_text='Upload date')),
        ('shownotes', blocks.PageChooserBlock(required=False, help_text='Choose shownotes page')),
    ]))

    class Meta:
        template = 'streams/episodes_block.html'
        icon = 'media'
        label = 'Podcast Episode'
