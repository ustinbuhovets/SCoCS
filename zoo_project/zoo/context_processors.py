import calendar
import pytz
from django.utils import timezone
from django.conf import settings


def zoo_context(request):
    """Глобальные переменные контекста для всех шаблонов."""
    now_utc = timezone.now()

    # Определяем часовой пояс пользователя
    user_tz_name = 'Europe/Minsk'
    if request.user.is_authenticated:
        try:
            user_tz_name = request.user.profile.timezone
        except Exception:
            pass

    try:
        user_tz = pytz.timezone(user_tz_name)
    except Exception:
        user_tz = pytz.timezone('Europe/Minsk')

    now_user = now_utc.astimezone(user_tz)
    now_utc_formatted = now_utc.strftime('%d/%m/%Y %H:%M')

    # Текстовый календарь текущего месяца
    cal = calendar.TextCalendar(firstweekday=0)
    calendar_text = cal.formatmonth(now_user.year, now_user.month)

    return {
        'current_datetime_utc': now_utc,
        'current_datetime_utc_formatted': now_utc_formatted,
        'current_datetime_user': now_user,
        'user_timezone': user_tz_name,
        'current_date_formatted': now_user.strftime('%d/%m/%Y'),
        'current_time_formatted': now_user.strftime('%H:%M'),
        'calendar_text': calendar_text,
        'zoo_city': settings.ZOO_CITY_NAME,
    }
