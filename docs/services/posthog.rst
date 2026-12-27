PostHog -- product analytics
============================

To use PostHog Cloud, copy the public project token from your PostHog
project settings into :file:`settings.py`::

    POSTHOG_PROJECT_TOKEN = 'phc_example'

The token is included in the page source. Use the project token that
starts with ``phc_``. Keep personal API keys private.

The default region is the US. For projects hosted in the EU, also set::

    POSTHOG_REGION = 'eu'

The :ttag:`analytical_head_bottom` tag loads the PostHog JavaScript SDK
automatically when configured. To use PostHog on its own, place these
tags just before the closing ``</head>`` tag instead::

    {% load posthog %}
    {% posthog %}

To disable tracking for internal visitors, set :const:`POSTHOG_INTERNAL_IPS`
to a list of IP addresses and include the request in the template context.
