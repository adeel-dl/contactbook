"""
API views for VehicleUser endpoints.
"""
import logging
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import VehicleUser
from .serializers import VehicleUserSerializer
from .search import get_elasticsearch_client

logger = logging.getLogger('vehicles')


class VehicleUserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for VehicleUser model.
    
    Provides CRUD operations and search functionality.
    Supports partial matching across name, email, mobile_number, and vehicle_number.
    """
    queryset = VehicleUser.objects.all()
    serializer_class = VehicleUserSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'email', 'mobile_number', 'vehicle_number']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Override to add logging for search queries.
        DRF's SearchFilter handles the ?search=<keyword> parameter automatically.
        """
        queryset = super().get_queryset()
        search_query = self.request.query_params.get('search', None)
        
        if search_query:
            # Log search queries for monitoring
            logger.info(f"Search query '{search_query}' executed")
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        """
        List all vehicle users with pagination.
        """
        try:
            response = super().list(request, *args, **kwargs)
            logger.info(f"List request returned {len(response.data.get('results', []))} items")
            return response
        except Exception as e:
            logger.error(f"Error in list view: {str(e)}", exc_info=True)
            raise
    
    def create(self, request, *args, **kwargs):
        """
        Create a new vehicle user.
        """
        try:
            response = super().create(request, *args, **kwargs)
            logger.info(f"Created vehicle user: {response.data.get('id')}")
            return response
        except Exception as e:
            logger.error(f"Error creating vehicle user: {str(e)}", exc_info=True)
            raise
    
    def update(self, request, *args, **kwargs):
        """
        Update a vehicle user.
        """
        try:
            response = super().update(request, *args, **kwargs)
            logger.info(f"Updated vehicle user: {kwargs.get('pk')}")
            return response
        except Exception as e:
            logger.error(f"Error updating vehicle user: {str(e)}", exc_info=True)
            raise
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete a vehicle user.
        """
        try:
            pk = kwargs.get('pk')
            super().destroy(request, *args, **kwargs)
            logger.info(f"Deleted vehicle user: {pk}")
            return Response(status=204)
        except Exception as e:
            logger.error(f"Error deleting vehicle user: {str(e)}", exc_info=True)
            raise
    
    @action(detail=False, methods=['get'], url_path='search-es')
    def search_elasticsearch(self, request):
        """
        Search VehicleUser records using Elasticsearch.
        Provides advanced full-text search with fuzzy matching.
        
        Query parameters:
        - q: Search query string (required)
        - size: Number of results to return (default: 20, max: 100)
        """
        search_query = request.query_params.get('q', '').strip()
        size = min(int(request.query_params.get('size', 20)), 100)
        
        if not search_query:
            return Response(
                {'error': 'Search query parameter "q" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            es_client = get_elasticsearch_client()
            
            # Check if index exists
            if not es_client.client.indices.exists(index=es_client.index_name):
                return Response(
                    {
                        'error': 'Elasticsearch index does not exist',
                        'message': 'Please sync data to Elasticsearch first'
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Perform Elasticsearch search
            results = es_client.search(search_query, size=size)
            
            # Get total count from Elasticsearch (use same query structure as search)
            search_body = {
                "query": {
                    "bool": {
                        "should": [
                            {
                                "multi_match": {
                                    "query": search_query,
                                    "fields": ["name^3", "email^3", "mobile_number^2", "vehicle_number^2"],
                                    "type": "best_fields",
                                    "fuzziness": "AUTO",
                                    "boost": 3.0
                                }
                            },
                            {
                                "bool": {
                                    "should": [
                                        {"match_phrase_prefix": {"name": {"query": search_query, "boost": 2.0}}},
                                        {"match_phrase_prefix": {"email": {"query": search_query, "boost": 2.0}}},
                                        {"prefix": {"mobile_number": {"value": search_query, "boost": 1.5}}},
                                        {"prefix": {"vehicle_number": {"value": search_query, "boost": 1.5}}}
                                    ],
                                    "minimum_should_match": 1
                                }
                            },
                            {
                                "query_string": {
                                    "query": f"*{search_query}*",
                                    "fields": ["name^2", "email^2", "mobile_number", "vehicle_number"],
                                    "default_operator": "OR",
                                    "boost": 1.0
                                }
                            }
                        ],
                        "minimum_should_match": 1
                    }
                }
            }
            count_response = es_client.client.search(
                index=es_client.index_name,
                body=search_body,
                size=0  # Only get count
            )
            # Handle both ES 7.x and 8.x response formats
            hits = count_response.get("hits", {})
            if isinstance(hits.get("total"), dict):
                # ES 8.x format
                total_count = hits["total"]["value"]
            else:
                # ES 7.x format
                total_count = hits.get("total", 0)
            
            logger.info(
                f"Elasticsearch search query '{search_query}' returned {len(results)} results "
                f"(total: {total_count})"
            )
            
            return Response({
                'count': len(results),
                'total': total_count,
                'query': search_query,
                'results': results
            })
            
        except Exception as e:
            logger.error(f"Error in Elasticsearch search: {str(e)}", exc_info=True)
            return Response(
                {
                    'error': 'Elasticsearch search failed',
                    'message': str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
