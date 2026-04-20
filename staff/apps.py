"""
App configuration for staff app.
"""

from django.apps import AppConfig


class StaffConfig(AppConfig):
    """Configuration class for the staff app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'staff'
