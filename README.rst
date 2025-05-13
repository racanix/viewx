============
tnt_viewx
============

tnt_viewx is a Django app...

Quick start
-----------

1. Add "polls" to your INSTALLED_APPS setting like this::

    INSTALLED_APPS = [
        ...,
        "tnt_viewx.generics.app.GenericAppConfig",
    ]

2. Include the polls URLconf in your project urls.py like this::

    path("viewx/", include("tnt_viewx.generics.urls")),


3. Visit the ``/viewx/`` URL to participate in the poll.