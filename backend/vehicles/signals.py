"""
Django signals for VehicleUser model.
Automatically syncs to Elasticsearch on create/update/delete.
"""
import logging
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import VehicleUser
from .tasks import sync_single_vehicle_user, delete_vehicle_user_from_elasticsearch

logger = logging.getLogger('vehicles')


@receiver(post_save, sender=VehicleUser)
def sync_vehicle_user_on_save(sender, instance, created, **kwargs):
    """
    Sync VehicleUser to Elasticsearch when saved.
    """
    try:
        # Use async task to avoid blocking the request
        sync_single_vehicle_user.delay(instance.id)
        logger.debug(f"Queued sync task for vehicle user {instance.id}")
    except Exception as e:
        logger.error(f"Error queuing sync task for vehicle user {instance.id}: {str(e)}", exc_info=True)


@receiver(post_delete, sender=VehicleUser)
def sync_vehicle_user_on_delete(sender, instance, **kwargs):
    """
    Delete VehicleUser from Elasticsearch when deleted from database.
    """
    try:
        # Use async task to avoid blocking the request
        delete_vehicle_user_from_elasticsearch.delay(instance.id)
        logger.debug(f"Queued delete task for vehicle user {instance.id}")
    except Exception as e:
        logger.error(f"Error queuing delete task for vehicle user {instance.id}: {str(e)}", exc_info=True)

