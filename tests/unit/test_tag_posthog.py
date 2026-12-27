import pytest
from django.http import HttpRequest
from django.template import Template, TemplateSyntaxError
from django.test.utils import override_settings
from utils import TagTestCase

from analytical.templatetags import analytical
from analytical.templatetags.posthog import PostHogNode
from analytical.utils import AnalyticalException


@override_settings(POSTHOG_PROJECT_TOKEN='phc_example')
class PostHogTagTestCase(TagTestCase):
    def test_tag(self):
        html = self.render_tag('posthog', 'posthog')
        assert 'https://us-assets.i.posthog.com/static/array.js' in html
        assert 'posthog.init("phc_example"' in html
        assert 'https://us.i.posthog.com' in html

    @override_settings(POSTHOG_REGION='eu')
    def test_eu_region(self):
        html = self.render_tag('posthog', 'posthog')
        assert 'https://eu-assets.i.posthog.com/static/array.js' in html
        assert 'https://eu.i.posthog.com' in html

    def test_head_bottom(self):
        nodes = analytical._load_template_nodes()
        assert PostHogNode in nodes['head_bottom']

    def test_no_arguments(self):
        with pytest.raises(TemplateSyntaxError, match="'posthog' takes no arguments"):
            Template('{% load posthog %}{% posthog "arg" %}')

    @override_settings(POSTHOG_PROJECT_TOKEN=None)
    def test_missing_token(self):
        with pytest.raises(AnalyticalException):
            self.render_tag('posthog', 'posthog')

    @override_settings(POSTHOG_PROJECT_TOKEN='phx_personal')
    def test_invalid_token(self):
        with pytest.raises(AnalyticalException):
            self.render_tag('posthog', 'posthog')

    @override_settings(POSTHOG_REGION='invalid')
    def test_invalid_region(self):
        with pytest.raises(AnalyticalException):
            self.render_tag('posthog', 'posthog')

    @override_settings(POSTHOG_INTERNAL_IPS=['127.0.0.1'])
    def test_internal_ip(self):
        request = HttpRequest()
        request.META['REMOTE_ADDR'] = '127.0.0.1'
        html = self.render_tag('posthog', 'posthog', {'request': request})
        assert html.startswith('<!-- PostHog disabled on internal IP address')
        assert html.endswith('-->')
