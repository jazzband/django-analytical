============================================
Plausible -- privacy-friendly web analytics
============================================

`Plausible`_ is an open-source, privacy-friendly web analytics tool.

.. _`Plausible`: https://plausible.io/


.. _plausible-installation:

Installation
============

To start using the Plausible integration, you must have installed the
django-analytical package and have added the ``analytical`` application
to :const:`INSTALLED_APPS` in your project :file:`settings.py` file.
See :doc:`../install` for details.

Next you need to add the Plausible template tag to your templates.
This step is only needed if you are not using the generic
:ttag:`analytical.*` tags.  If you are, skip to
:ref:`plausible-configuration`.

Load the :mod:`plausible` template tag library and insert the
:ttag:`plausible` tag at the bottom of the head section::

    {% load plausible %}
    <html>
    <head>
    ...
    {% plausible %}
    </head>
    ...
    </html>


.. _plausible-configuration:

Configuration
=============

Set :const:`PLAUSIBLE_DOMAIN` in your project :file:`settings.py` file::

    PLAUSIBLE_DOMAIN = 'example.com'

You may optionally pass a comma-separated list of domains. If you do not set
:const:`PLAUSIBLE_DOMAIN`, the tracking code will not be rendered.

For self-hosted instances or extended scripts, set
:const:`PLAUSIBLE_SCRIPT_URL`::

    PLAUSIBLE_SCRIPT_URL = 'https://analytics.example.com/js/script.js'

It defaults to ``https://plausible.io/js/script.js``.


.. _plausible-internal-ips:

Internal IP addresses
---------------------

By default, if the client IP is in :const:`PLAUSIBLE_INTERNAL_IPS` (defaults
to :const:`ANALYTICAL_INTERNAL_IPS`), the tracking code is commented out.
