"""
Handlers paketi
Barcha bot handlerlarini o'z ichiga oladi
"""

from . import common
from . import admin_volunteers
from . import admin_events
from . import admin_attendance
from . import admin_statistics

__all__ = [
    'common',
    'admin_volunteers',
    'admin_events',
    'admin_attendance',
    'admin_statistics'
]