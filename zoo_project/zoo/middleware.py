import pytz
import logging
from django.utils import timezone

logger = logging.getLogger('zoo')


class TimezoneMiddleware:
    """Устанавливает часовой пояс пользователя из профиля."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tz_name = 'Europe/Minsk'
        if request.user.is_authenticated:
            try:
                tz_name = request.user.profile.timezone
            except Exception:
                pass
        try:
            tz = pytz.timezone(tz_name)
            timezone.activate(tz)
        except pytz.exceptions.UnknownTimeZoneError:
            timezone.deactivate()
        response = self.get_response(request)
        timezone.deactivate()
        return response
