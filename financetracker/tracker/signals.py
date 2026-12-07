from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import UserProfile


@receiver(post_save, sender=User)
def ensure_user_profile(sender, instance, created, **kwargs):
    """Make sure every new user has a UserProfile. Uses get_or_create to be idempotent."""
    if created:
        UserProfile.objects.get_or_create(user=instance)
