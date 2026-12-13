"""
Django Admin configuration for VehicleUser model.
Includes CSV import/export and Elasticsearch sync trigger.
"""
import csv
import logging
from django.contrib import admin, messages
from django.http import HttpResponse
from django.utils.html import format_html
from .models import VehicleUser
from .tasks import sync_vehicle_users_to_elasticsearch
from .search import get_elasticsearch_client

logger = logging.getLogger('vehicles')


class VehicleUserAdmin(admin.ModelAdmin):
    """
    Admin interface for VehicleUser model.
    Provides CSV import/export and Elasticsearch sync functionality.
    """
    list_display = ['name', 'email', 'mobile_number', 'vehicle_number', 'created_at', 'sync_status']
    list_filter = ['created_at']
    search_fields = ['name', 'email', 'mobile_number', 'vehicle_number']
    readonly_fields = ['created_at', 'sync_status']
    ordering = ['-created_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('name', 'email', 'mobile_number')
        }),
        ('Vehicle Information', {
            'fields': ('vehicle_number',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'sync_status'),
            'classes': ('collapse',)
        }),
    )
    
    actions = [
        'export_as_csv', 
        'sync_to_elasticsearch', 
        'sync_all_to_elasticsearch',
        'clean_elasticsearch_data',
        'delete_elasticsearch_index'
    ]
    
    def sync_status(self, obj):
        """
        Display actual sync status by checking if record exists in Elasticsearch.
        """
        try:
            es_client = get_elasticsearch_client()
            
            # Check if index exists
            if not es_client.client.indices.exists(index=es_client.index_name):
                return format_html('<span style="color: orange;">⚠ Index Not Created</span>')
            
            # Check if document exists in Elasticsearch
            try:
                response = es_client.client.get(
                    index=es_client.index_name,
                    id=obj.id
                )
                if response.get('found'):
                    return format_html('<span style="color: green;">✓ Synced</span>')
                else:
                    return format_html('<span style="color: red;">✗ Not Synced</span>')
            except Exception:
                # Document doesn't exist (404)
                return format_html('<span style="color: red;">✗ Not Synced</span>')
                
        except Exception as e:
            logger.debug(f"Error checking sync status for {obj.id}: {str(e)}")
            return format_html('<span style="color: gray;">? Unknown</span>')
    
    sync_status.short_description = 'Elasticsearch Status'
    sync_status.admin_order_field = 'id'  # Allow sorting (though it's a computed field)
    
    def export_as_csv(self, request, queryset):
        """
        Export selected VehicleUser records as CSV.
        """
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="vehicle_users.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['ID', 'Name', 'Email', 'Mobile Number', 'Vehicle Number', 'Created At'])
        
        for obj in queryset:
            writer.writerow([
                obj.id,
                obj.name,
                obj.email,
                obj.mobile_number,
                obj.vehicle_number,
                obj.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        self.message_user(request, f"Exported {queryset.count()} records to CSV.", messages.SUCCESS)
        logger.info(f"Exported {queryset.count()} vehicle users to CSV")
        return response
    
    export_as_csv.short_description = "Export selected records as CSV"
    
    def sync_to_elasticsearch(self, request, queryset):
        """
        Trigger Celery task to sync selected records to Elasticsearch.
        """
        try:
            # Get IDs of selected records
            vehicle_user_ids = list(queryset.values_list('id', flat=True))
            
            # Trigger the sync task with specific IDs
            task = sync_vehicle_users_to_elasticsearch.delay(vehicle_user_ids=vehicle_user_ids)
            
            self.message_user(
                request,
                f"Elasticsearch sync task queued successfully. Task ID: {task.id}. "
                f"Syncing {queryset.count()} selected records. "
                f"Check Celery logs for progress.",
                messages.SUCCESS
            )
            logger.info(f"Elasticsearch sync task triggered: {task.id} for {len(vehicle_user_ids)} records")
        except Exception as e:
            self.message_user(
                request,
                f"Error triggering sync task: {str(e)}. Make sure Celery worker is running.",
                messages.ERROR
            )
            logger.error(f"Error triggering Elasticsearch sync: {str(e)}", exc_info=True)
    
    sync_to_elasticsearch.short_description = "Sync selected records to Elasticsearch"
    
    def sync_all_to_elasticsearch(self, request, queryset):
        """
        Trigger Celery task to sync ALL records to Elasticsearch (ignores selection).
        Works even if no records are selected.
        """
        try:
            # Sync all records regardless of selection
            task = sync_vehicle_users_to_elasticsearch.delay()
            
            total_count = VehicleUser.objects.count()
            self.message_user(
                request,
                f"Elasticsearch sync task queued successfully. Task ID: {task.id}. "
                f"Syncing all {total_count} records. "
                f"Check Celery logs for progress.",
                messages.SUCCESS
            )
            logger.info(f"Full Elasticsearch sync task triggered: {task.id} for all records")
        except Exception as e:
            self.message_user(
                request,
                f"Error triggering sync task: {str(e)}. Make sure Celery worker is running.",
                messages.ERROR
            )
            logger.error(f"Error triggering full Elasticsearch sync: {str(e)}", exc_info=True)
    
    sync_all_to_elasticsearch.short_description = "Sync ALL records to Elasticsearch"
    
    def clean_elasticsearch_data(self, request, queryset):
        """
        Delete all documents from Elasticsearch index (keeps index structure).
        This action ignores the queryset selection and cleans all ES data.
        Works even if no records are selected.
        """
        try:
            es_client = get_elasticsearch_client()
            
            # Check if index exists
            if not es_client.client.indices.exists(index=es_client.index_name):
                self.message_user(
                    request,
                    "Elasticsearch index does not exist. Nothing to clean.",
                    messages.WARNING
                )
                return
            
            # Perform cleanup
            result = es_client.delete_all_documents()
            
            if 'error' in result:
                self.message_user(
                    request,
                    f"Error cleaning Elasticsearch data: {result['error']}",
                    messages.ERROR
                )
                logger.error(f"Error cleaning Elasticsearch: {result['error']}")
            else:
                deleted_count = result.get('deleted', 0)
                total_count = result.get('total', 0)
                self.message_user(
                    request,
                    f"Successfully deleted {deleted_count} of {total_count} documents from Elasticsearch index. "
                    f"Index structure preserved.",
                    messages.SUCCESS
                )
                logger.info(f"Cleaned {deleted_count} documents from Elasticsearch via admin")
                
        except Exception as e:
            self.message_user(
                request,
                f"Error cleaning Elasticsearch data: {str(e)}",
                messages.ERROR
            )
            logger.error(f"Error cleaning Elasticsearch data: {str(e)}", exc_info=True)
    
    clean_elasticsearch_data.short_description = "Clean ALL data from Elasticsearch (keeps index)"
    
    def delete_elasticsearch_index(self, request, queryset):
        """
        Delete the entire Elasticsearch index (including structure).
        WARNING: This is a destructive operation!
        """
        try:
            es_client = get_elasticsearch_client()
            
            # Check if index exists
            if not es_client.client.indices.exists(index=es_client.index_name):
                self.message_user(
                    request,
                    "Elasticsearch index does not exist. Nothing to delete.",
                    messages.WARNING
                )
                return
            
            # Perform deletion
            success = es_client.delete_index()
            
            if success:
                self.message_user(
                    request,
                    "Successfully deleted Elasticsearch index. You can recreate it by syncing data.",
                    messages.SUCCESS
                )
                logger.warning(f"Elasticsearch index deleted via admin")
            else:
                self.message_user(
                    request,
                    "Failed to delete Elasticsearch index. Check logs for details.",
                    messages.ERROR
                )
                
        except Exception as e:
            self.message_user(
                request,
                f"Error deleting Elasticsearch index: {str(e)}",
                messages.ERROR
            )
            logger.error(f"Error deleting Elasticsearch index: {str(e)}", exc_info=True)
    
    delete_elasticsearch_index.short_description = "Delete Elasticsearch index (WARNING: Destructive!)"
    
    def changelist_view(self, request, extra_context=None):
        """
        Override changelist_view to allow actions without selection.
        These actions work on all data regardless of selection.
        """
        # Check if action is one that doesn't require selection
        if request.method == 'POST':
            action = request.POST.get('action')
            if action in ['sync_all_to_elasticsearch', 'clean_elasticsearch_data', 'delete_elasticsearch_index']:
                # If no records selected, inject at least one ID to make Django happy
                # The action methods will ignore the queryset anyway
                if not request.POST.getlist(admin.helpers.ACTION_CHECKBOX_NAME):
                    # Get the first record ID to use as a dummy selection
                    first_record = VehicleUser.objects.first()
                    if first_record:
                        # Create a mutable copy of POST
                        post_data = request.POST.copy()
                        post_data.setlist(admin.helpers.ACTION_CHECKBOX_NAME, [str(first_record.id)])
                        request.POST = post_data
                    else:
                        # No records exist, but we still want to allow the action
                        # Create a dummy ID that won't match anything
                        post_data = request.POST.copy()
                        post_data.setlist(admin.helpers.ACTION_CHECKBOX_NAME, ['0'])
                        request.POST = post_data
        
        return super().changelist_view(request, extra_context)
    
    def save_model(self, request, obj, form, change):
        """
        Override save to log admin actions.
        """
        super().save_model(request, obj, form, change)
        action = "updated" if change else "created"
        logger.info(f"Vehicle user {action} via admin: {obj.id} - {obj.email}")
    
    def delete_model(self, request, obj):
        """
        Override delete to log admin actions.
        """
        super().delete_model(request, obj)
        logger.info(f"Vehicle user deleted via admin: {obj.id} - {obj.email}")


# Register the model
admin.site.register(VehicleUser, VehicleUserAdmin)
