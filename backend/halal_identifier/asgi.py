"""
ASGI config for halal_identifier project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'halal_identifier.settings')

application = get_asgi_application()

