from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.utils import OperationalError, ProgrammingError

from .models import User


@receiver(post_save, sender=User)
def sync_user_group_after_save(sender, instance, **kwargs):
    """Keep the Django Group assignment aligned with the business role field."""
    try:
        from apps.common.permissions import sync_user_role_group
        sync_user_role_group(instance)
    except (OperationalError, ProgrammingError):
        # During initial migrations auth_group may not exist yet.
        return
