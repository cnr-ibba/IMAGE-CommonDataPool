import re

from rest_framework.renderers import BrowsableAPIRenderer, JSONRenderer


# The two legacy hosts in CDP records have been retired. Match only links
# where urlize used the same DAD-IS prefix for both the href and the label.
DADIS_HREF = re.compile(
    r'(?<=<a href=")'
    r'(?P<base>https://(?:fao-dadis-breed-detail|dadis-breed-4eff5|'
    r'dadis-breed-datasheet-ws)\.firebaseapp\.com/\?)[^"]*'
    r'(?="[^>]*>(?P=base)(?P<query>[^"<>\s]+)</a>)')


class DADISBrowsableAPIRenderer(BrowsableAPIRenderer):
    """Keep DAD-IS links usable without changing the displayed JSON."""

    def render(self, data, accepted_media_type=None, renderer_context=None):
        html = super().render(data, accepted_media_type, renderer_context)

        # Django's urlize re-encodes the query in the href, spelling spaces
        # as +. DAD-IS treats + literally. The HTML-escaped label still
        # contains the original query, including %20 and literal escapes.
        return DADIS_HREF.sub(
            r'https://dadis-breed-datasheet-ws.firebaseapp.com/?\g<query>',
            html)


DADIS_RENDERERS = (JSONRenderer, DADISBrowsableAPIRenderer)
