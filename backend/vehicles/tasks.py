"""
Celery tasks for VehicleUser operations.
"""
import logging
from celery import shared_task
from django.db import transaction
from .models import VehicleUser
from .search import get_elasticsearch_client

logger = logging.getLogger('vehicles')


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def sync_vehicle_users_to_elasticsearch(self, vehicle_user_ids=None):
    """
    Sync VehicleUser records to Elasticsearch.
    
    This task is idempotent and safe for repeated runs.
    It can sync all records or a specific set of records.
    
    Args:
        vehicle_user_ids: Optional list of specific VehicleUser IDs to sync.
                         If None, syncs all records.
    
    Returns:
        dict: Statistics about the sync operation
    """
    try:
        es_client = get_elasticsearch_client()
        
        # Ensure index exists
        if not es_client.create_index():
            error_msg = "Failed to create Elasticsearch index"
            logger.error(error_msg)
            raise Exception(error_msg)
        
        # Get records to sync
        if vehicle_user_ids:
            queryset = VehicleUser.objects.filter(id__in=vehicle_user_ids)
            logger.info(f"Syncing {queryset.count()} specific vehicle users to Elasticsearch")
        else:
            queryset = VehicleUser.objects.all()
            logger.info(f"Syncing all {queryset.count()} vehicle users to Elasticsearch")
        
        # Bulk index in chunks to avoid memory issues
        chunk_size = 500
        total_success = 0
        total_failed = 0
        
        for i in range(0, queryset.count(), chunk_size):
            chunk = queryset[i:i + chunk_size]
            result = es_client.bulk_index(list(chunk))
            total_success += result['success']
            total_failed += result['failed']
            
            logger.info(
                f"Processed chunk {i // chunk_size + 1}: "
                f"{result['success']} succeeded, {result['failed']} failed"
            )
        
        result = {
            'success': total_success,
            'failed': total_failed,
            'total': queryset.count()
        }
        
        logger.info(
            f"Elasticsearch sync completed: {total_success} succeeded, "
            f"{total_failed} failed out of {queryset.count()} total"
        )
        
        return result
        
    except Exception as exc:
        logger.error(f"Error syncing to Elasticsearch: {str(exc)}", exc_info=True)
        # Retry the task
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def sync_single_vehicle_user(self, vehicle_user_id):
    """
    Sync a single VehicleUser record to Elasticsearch.
    
    Args:
        vehicle_user_id: ID of the VehicleUser to sync
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        es_client = get_elasticsearch_client()
        
        # Ensure index exists
        es_client.create_index()
        
        try:
            vehicle_user = VehicleUser.objects.get(id=vehicle_user_id)
            success = es_client.index_document(vehicle_user)
            
            if success:
                logger.info(f"Synced vehicle user {vehicle_user_id} to Elasticsearch")
            else:
                logger.warning(f"Failed to sync vehicle user {vehicle_user_id} to Elasticsearch")
            
            return success
            
        except VehicleUser.DoesNotExist:
            logger.warning(f"VehicleUser {vehicle_user_id} does not exist")
            # Delete from Elasticsearch if it exists there
            es_client.delete_document(vehicle_user_id)
            return True
            
    except Exception as exc:
        logger.error(f"Error syncing vehicle user {vehicle_user_id}: {str(exc)}", exc_info=True)
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def delete_vehicle_user_from_elasticsearch(self, vehicle_user_id):
    """
    Delete a VehicleUser record from Elasticsearch.
    
    Args:
        vehicle_user_id: ID of the VehicleUser to delete
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        es_client = get_elasticsearch_client()
        success = es_client.delete_document(vehicle_user_id)
        
        if success:
            logger.info(f"Deleted vehicle user {vehicle_user_id} from Elasticsearch")
        else:
            logger.warning(f"Failed to delete vehicle user {vehicle_user_id} from Elasticsearch")
        
        return success
        
    except Exception as exc:
        logger.error(f"Error deleting vehicle user {vehicle_user_id}: {str(exc)}", exc_info=True)
        raise self.retry(exc=exc)

