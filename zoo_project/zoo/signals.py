from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
import logging

logger = logging.getLogger('zoo')


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Автоматически создаём профиль при регистрации пользователя."""
    if created:
        from accounts.models import UserProfile
        profile, was_created = UserProfile.objects.get_or_create(user=instance)
        if was_created:
            logger.info(f'UserProfile created for: {instance.username}')
