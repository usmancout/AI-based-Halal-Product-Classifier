"""
WSGI config for halal_identifier project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'halal_identifier.settings')

application = get_wsgi_application()

