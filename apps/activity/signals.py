from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.core.tenancy import get_current_user_id
from apps.crm.models import Company, Contact

from .models import ActivityLog


def _current_user_or_none():
    user_id = get_current_user_id()
    if not user_id:
        return None
    from apps.accounts.models import User

    return User.objects.filter(id=user_id).first()


@receiver(post_save, sender=Company)
def company_saved(sender, instance: Company, created, **kwargs):
    user = _current_user_or_none()
    action = ActivityLog.Action.CREATE if created else ActivityLog.Action.UPDATE
    if not created and getattr(instance, "is_deleted", False):
        action = ActivityLog.Action.DELETE
    ActivityLog.objects.create(
        user=user,
        action=action,
        model_name="Company",
        object_id=str(instance.id),
    )


@receiver(post_delete, sender=Company)
def company_deleted(sender, instance: Company, **kwargs):
    user = _current_user_or_none()
    ActivityLog.objects.create(
        user=user,
        action=ActivityLog.Action.DELETE,
        model_name="Company",
        object_id=str(instance.id),
    )


@receiver(post_save, sender=Contact)
def contact_saved(sender, instance: Contact, created, **kwargs):
    user = _current_user_or_none()
    action = ActivityLog.Action.CREATE if created else ActivityLog.Action.UPDATE
    if not created and getattr(instance, "is_deleted", False):
        action = ActivityLog.Action.DELETE
    ActivityLog.objects.create(
        user=user,
        action=action,
        model_name="Contact",
        object_id=str(instance.id),
    )


@receiver(post_delete, sender=Contact)
def contact_deleted(sender, instance: Contact, **kwargs):
    user = _current_user_or_none()
    ActivityLog.objects.create(
        user=user,
        action=ActivityLog.Action.DELETE,
        model_name="Contact",
        object_id=str(instance.id),
    )
