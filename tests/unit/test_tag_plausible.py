"""
Tests for the Plausible template tags.
"""

import pytest
from django.http import HttpRequest
from django.template import Context, Template, TemplateSyntaxError
from django.test import override_settings
from utils import TagTestCase

from analytical.templatetags.analytical import _load_template_nodes
from analytical.templatetags.plausible import PlausibleNode
from analytical.utils import AnalyticalException

expected_html = (
    '<script defer data-domain="example.com" '
    'src="https://plausible.io/js/script.js"></script>\n'
)


@override_settings(PLAUSIBLE_DOMAIN='example.com')
class PlausibleTagTestCase(TagTestCase):
    maxDiff = None

    def test_tag(self):
        html = self.render_tag('plausible', 'plausible')
        assert expected_html == html

    def test_node(self):
        html = PlausibleNode().render(Context({}))
        assert expected_html == html

    @override_settings(
        PLAUSIBLE_DOMAIN='example.com,app.example.com',
        PLAUSIBLE_SCRIPT_URL='https://analytics.example.com/js/script.outbound-links.js',
    )
    def test_custom_script_url_and_multiple_domains(self):
        html = PlausibleNode().render(Context({}))
        assert html == (
            '<script defer data-domain="example.com,app.example.com" '
            'src="https://analytics.example.com/js/script.outbound-links.js"></script>\n'
        )

    def test_tags_take_no_args(self):
        with pytest.raises(TemplateSyntaxError, match="'plausible' takes no arguments"):
            Template('{% load plausible %}{% plausible "arg" %}').render(Context({}))

    @override_settings(PLAUSIBLE_DOMAIN=None)
    def test_no_domain(self):
        with pytest.raises(
            AnalyticalException, match='PLAUSIBLE_DOMAIN setting is not set'
        ):
            PlausibleNode()

    @override_settings(PLAUSIBLE_DOMAIN='not a domain!')
    def test_invalid_domain(self):
        with pytest.raises(AnalyticalException, match='PLAUSIBLE_DOMAIN setting'):
            PlausibleNode()

    @override_settings(PLAUSIBLE_SCRIPT_URL='javascript:alert(1)')
    def test_invalid_script_url(self):
        with pytest.raises(AnalyticalException, match='PLAUSIBLE_SCRIPT_URL setting'):
            PlausibleNode()

    @override_settings(ANALYTICAL_INTERNAL_IPS=['1.1.1.1'])
    def test_render_internal_ip(self):
        request = HttpRequest()
        request.META['REMOTE_ADDR'] = '1.1.1.1'
        context = Context({'request': request})

        actual_html = PlausibleNode().render(context)
        disabled_html = '\n'.join(
            [
                '<!-- Plausible disabled on internal IP address',
                expected_html,
                '-->',
            ]
        )
        assert disabled_html == actual_html

    def test_contribute_to_analytical(self):
        template_nodes = _load_template_nodes()
        assert template_nodes == {
            'head_top': [],
            'head_bottom': [PlausibleNode],
            'body_top': [],
            'body_bottom': [],
        }
