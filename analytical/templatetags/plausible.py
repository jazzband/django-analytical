"""
Plausible Analytics template tags.
"""

import re

from django.conf import settings
from django.template import Library, Node, TemplateSyntaxError

from analytical.utils import (
    AnalyticalException,
    disable_html,
    get_required_setting,
    is_internal_ip,
)

# Comma-separated domain names (e.g. "example.com" or "example.com,app.example.com")
DOMAIN_RE = re.compile(r'^[A-Za-z0-9.-]+(,[A-Za-z0-9.-]+)*$')
DEFAULT_SCRIPT_URL = 'https://plausible.io/js/script.js'
SCRIPT_URL_RE = re.compile(r'^https?://\S+$|^/\S+$')

TRACKING_CODE = (
    '<script defer data-domain="%(domain)s" src="%(script_url)s"></script>\n'
)

register = Library()


@register.tag
def plausible(parser, token):
    """
    Plausible Analytics tracking template tag.

    Renders the Plausible script tag using ``PLAUSIBLE_DOMAIN`` and optional
    ``PLAUSIBLE_SCRIPT_URL`` (defaults to ``https://plausible.io/js/script.js``).
    """
    bits = token.split_contents()
    if len(bits) > 1:
        raise TemplateSyntaxError("'%s' takes no arguments" % bits[0])
    return PlausibleNode()


class PlausibleNode(Node):
    def __init__(self):
        self.domain = get_required_setting(
            'PLAUSIBLE_DOMAIN',
            DOMAIN_RE,
            'must be a domain name (or comma-separated list of domain names)',
        )
        script_url = getattr(settings, 'PLAUSIBLE_SCRIPT_URL', None)
        if script_url is None:
            self.script_url = DEFAULT_SCRIPT_URL
        elif isinstance(script_url, str) and SCRIPT_URL_RE.match(script_url):
            self.script_url = script_url
        else:
            raise AnalyticalException(
                'PLAUSIBLE_SCRIPT_URL setting: must be an http(s) URL or root-relative path: %r'
                % (script_url,)
            )

    def render(self, context):
        html = TRACKING_CODE % {
            'domain': self.domain,
            'script_url': self.script_url,
        }
        if is_internal_ip(context, 'PLAUSIBLE'):
            html = disable_html(html, 'Plausible')
        return html


def contribute_to_analytical(add_node):
    PlausibleNode()  # ensure properly configured
    add_node('head_bottom', PlausibleNode)
