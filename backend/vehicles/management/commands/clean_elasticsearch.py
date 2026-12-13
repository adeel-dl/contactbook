"""
Django management command to clean all data from Elasticsearch index.
"""
from django.core.management.base import BaseCommand
from vehicles.search import get_elasticsearch_client


class Command(BaseCommand):
    help = 'Delete all documents from Elasticsearch index (keeps index structure)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--delete-index',
            action='store_true',
            help='Delete the entire index (including structure) instead of just documents',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Skip confirmation prompt',
        )

    def handle(self, *args, **options):
        es_client = get_elasticsearch_client()
        
        # Check if index exists
        if not es_client.client.indices.exists(index=es_client.index_name):
            self.stdout.write(
                self.style.WARNING(f'Elasticsearch index "{es_client.index_name}" does not exist.')
            )
            return
        
        delete_index = options.get('delete_index', False)
        force = options.get('force', False)
        
        if delete_index:
            # Delete entire index
            if not force:
                confirm = input(
                    f'Are you sure you want to DELETE the entire index "{es_client.index_name}"? '
                    f'This will remove all data and structure. Type "yes" to confirm: '
                )
                if confirm.lower() != 'yes':
                    self.stdout.write(self.style.WARNING('Operation cancelled.'))
                    return
            
            success = es_client.delete_index()
            if success:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully deleted Elasticsearch index: {es_client.index_name}'
                    )
                )
            else:
                self.stdout.write(
                    self.style.ERROR('Failed to delete index. Check logs for details.')
                )
        else:
            # Delete all documents only
            if not force:
                confirm = input(
                    f'Are you sure you want to delete ALL documents from "{es_client.index_name}"? '
                    f'This will keep the index structure. Type "yes" to confirm: '
                )
                if confirm.lower() != 'yes':
                    self.stdout.write(self.style.WARNING('Operation cancelled.'))
                    return
            
            result = es_client.delete_all_documents()
            
            if 'error' in result:
                self.stdout.write(
                    self.style.ERROR(f'Error: {result["error"]}')
                )
            else:
                deleted_count = result.get('deleted', 0)
                total_count = result.get('total', 0)
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully deleted {deleted_count} of {total_count} documents '
                        f'from Elasticsearch index "{es_client.index_name}". '
                        f'Index structure preserved.'
                    )
                )

