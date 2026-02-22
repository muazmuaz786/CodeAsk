from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache
from user.models import User

@receiver(post_save, sender=User)
def invalidate_user_cache_on_save(sender, instance, created, **kwargs):
    """Invalidate user cache when a user is saved"""
    cache.delete(f'user_{instance.id}')
    cache.delete('users_list')


@receiver(post_delete, sender=User)
def invalidate_user_cache_on_delete(sender, instance, **kwargs):
    """Invalidate user cache when a user is deleted"""
    cache.delete(f'user_{instance.id}')
    cache.delete('users_list')


def apps_default_config():
    """Register signals in apps.py"""
    return 'UserConfig'