"""PostHog Cloud template tag."""

import re

from django.conf import settings
from django.template import Library, Node, TemplateSyntaxError

from analytical.utils import (
    AnalyticalException,
    disable_html,
    get_required_setting,
    is_internal_ip,
)

PROJECT_TOKEN_RE = re.compile(r'\Aphc_[A-Za-z0-9_-]+\Z')
TRACKING_CODE = """
<script async src="https://%(region)s-assets.i.posthog.com/static/array.js"
        onload='posthog.init("%(token)s", {api_host: "https://%(region)s.i.posthog.com"})'></script>
"""

register = Library()


@register.tag
def posthog(parser, token):
    if len(token.split_contents()) > 1:
        raise TemplateSyntaxError("'posthog' takes no arguments")
    return PostHogNode()


class PostHogNode(Node):
    def __init__(self):
        self.project_token = get_required_setting(
            'POSTHOG_PROJECT_TOKEN', PROJECT_TOKEN_RE, 'must be a PostHog project token'
        )
        self.region = getattr(settings, 'POSTHOG_REGION', 'us')
        if self.region not in ('us', 'eu'):
            raise AnalyticalException("POSTHOG_REGION must be 'us' or 'eu'")

    def render(self, context):
        html = TRACKING_CODE % {'token': self.project_token, 'region': self.region}
        if is_internal_ip(context, 'POSTHOG'):
            html = disable_html(html, 'PostHog')
        return html


def contribute_to_analytical(add_node):
    PostHogNode()
    add_node('head_bottom', PostHogNode)
