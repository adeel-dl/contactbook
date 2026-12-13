"""
Elasticsearch integration utilities for VehicleUser model.
Handles index creation, document transformation, and sync operations.
"""
import logging
from typing import List, Dict, Optional
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError, RequestError
from django.conf import settings
from .models import VehicleUser

logger = logging.getLogger('vehicles')


class ElasticsearchClient:
    """
    Elasticsearch client wrapper for VehicleUser operations.
    """
    
    def __init__(self):
        """
        Initialize Elasticsearch client with settings from Django config.
        Compatible with Elasticsearch 8.x client API.
        """
        # Build connection URL
        scheme = 'https' if settings.ELASTICSEARCH_USE_SSL else 'http'
        hosts = [f"{scheme}://{settings.ELASTICSEARCH_HOST}:{settings.ELASTICSEARCH_PORT}"]
        
        # Prepare client kwargs (Elasticsearch 8.x compatible)
        client_kwargs = {
            'hosts': hosts,
            'request_timeout': 30,
        }
        
        # Add SSL verification settings if using SSL
        if settings.ELASTICSEARCH_USE_SSL:
            # For Elasticsearch 8.x, SSL verification is handled via basic_auth or api_key
            # If verify_certs is False, we can disable warnings
            if not settings.ELASTICSEARCH_VERIFY_CERTS:
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                # For Elasticsearch 8.x, use ssl_assert_hostname=False to disable hostname verification
                client_kwargs['ssl_assert_hostname'] = False
        
        self.client = Elasticsearch(**client_kwargs)
        self.index_name = settings.ELASTICSEARCH_INDEX_NAME
    
    def create_index(self) -> bool:
        """
        Create Elasticsearch index with proper mapping for VehicleUser.
        
        Returns:
            bool: True if index was created successfully, False otherwise
        """
        mapping = {
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "name": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "email": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "mobile_number": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "vehicle_number": {
                        "type": "text",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "created_at": {"type": "date"}
                }
            }
        }
        
        try:
            if self.client.indices.exists(index=self.index_name):
                logger.info(f"Index {self.index_name} already exists")
                return True
            
            self.client.indices.create(index=self.index_name, body=mapping)
            logger.info(f"Created Elasticsearch index: {self.index_name}")
            return True
            
        except ConnectionError as e:
            logger.error(f"Failed to connect to Elasticsearch: {str(e)}")
            return False
        except RequestError as e:
            logger.error(f"Failed to create index: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error creating index: {str(e)}", exc_info=True)
            return False
    
    
    def vehicle_user_to_document(self, vehicle_user: VehicleUser) -> Dict:
        """
        Transform VehicleUser model instance to Elasticsearch document.
        
        Args:
            vehicle_user: VehicleUser model instance
            
        Returns:
            dict: Document ready for Elasticsearch indexing
        """
        return {
            "id": vehicle_user.id,
            "name": vehicle_user.name,
            "email": vehicle_user.email,
            "mobile_number": vehicle_user.mobile_number,
            "vehicle_number": vehicle_user.vehicle_number,
            "created_at": vehicle_user.created_at.isoformat() if vehicle_user.created_at else None,
        }
    
    def index_document(self, vehicle_user: VehicleUser) -> bool:
        """
        Index a single VehicleUser document.
        
        Args:
            vehicle_user: VehicleUser model instance
            
        Returns:
            bool: True if indexing was successful, False otherwise
        """
        try:
            doc = self.vehicle_user_to_document(vehicle_user)
            self.client.index(
                index=self.index_name,
                id=vehicle_user.id,
                document=doc
            )
            logger.debug(f"Indexed vehicle user {vehicle_user.id} to Elasticsearch")
            return True
        except Exception as e:
            logger.error(f"Error indexing vehicle user {vehicle_user.id}: {str(e)}", exc_info=True)
            return False
    
    def bulk_index(self, vehicle_users: List[VehicleUser]) -> Dict[str, int]:
        """
        Bulk index multiple VehicleUser documents.
        
        Args:
            vehicle_users: List of VehicleUser model instances
            
        Returns:
            dict: Statistics with 'success' and 'failed' counts
        """
        if not vehicle_users:
            return {'success': 0, 'failed': 0}
        
        # Ensure index exists
        self.create_index()
        
        actions = []
        for vehicle_user in vehicle_users:
            doc = self.vehicle_user_to_document(vehicle_user)
            actions.append({
                "_index": self.index_name,
                "_id": vehicle_user.id,
                "_source": doc
            })
        
        success_count = 0
        failed_count = 0
        
        try:
            from elasticsearch.helpers import bulk
            
            success, failed = bulk(self.client, actions, chunk_size=500, raise_on_error=False)
            success_count = len(success)
            failed_count = len(failed)
            
            if failed:
                logger.warning(f"Failed to index {failed_count} documents")
                for item in failed[:10]:  # Log first 10 failures
                    logger.error(f"Failed document: {item}")
            
            logger.info(f"Bulk indexed {success_count} documents, {failed_count} failed")
            
        except Exception as e:
            logger.error(f"Error in bulk indexing: {str(e)}", exc_info=True)
            failed_count = len(vehicle_users)
        
        return {'success': success_count, 'failed': failed_count}
    
    def delete_document(self, vehicle_user_id: int) -> bool:
        """
        Delete a document from Elasticsearch.
        
        Args:
            vehicle_user_id: ID of the VehicleUser to delete
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        try:
            self.client.delete(index=self.index_name, id=vehicle_user_id)
            logger.debug(f"Deleted vehicle user {vehicle_user_id} from Elasticsearch")
            return True
        except Exception as e:
            logger.error(f"Error deleting vehicle user {vehicle_user_id}: {str(e)}", exc_info=True)
            return False
    
    def delete_all_documents(self) -> Dict[str, int]:
        """
        Delete all documents from the Elasticsearch index.
        This will remove all data but keep the index structure.
        
        Returns:
            dict: Statistics with 'deleted' count
        """
        try:
            if not self.client.indices.exists(index=self.index_name):
                logger.warning(f"Index {self.index_name} does not exist")
                return {'deleted': 0, 'error': 'Index does not exist'}
            
            # Use delete_by_query to delete all documents
            delete_body = {
                "query": {
                    "match_all": {}
                }
            }
            
            response = self.client.delete_by_query(
                index=self.index_name,
                body=delete_body,
                refresh=True
            )
            
            deleted_count = response.get('deleted', 0)
            logger.info(f"Deleted {deleted_count} documents from Elasticsearch index {self.index_name}")
            
            return {
                'deleted': deleted_count,
                'total': response.get('total', 0),
            }
        except Exception as e:
            logger.error(f"Error deleting all documents from Elasticsearch: {str(e)}", exc_info=True)
            return {
                'deleted': 0,
                'error': str(e)
            }
    
    def delete_index(self) -> bool:
        """
        Delete the entire Elasticsearch index (including all data and structure).
        Use with caution!
        
        Returns:
            bool: True if index was deleted successfully, False otherwise
        """
        try:
            if self.client.indices.exists(index=self.index_name):
                self.client.indices.delete(index=self.index_name)
                logger.warning(f"Deleted Elasticsearch index: {self.index_name}")
                return True
            else:
                logger.info(f"Index {self.index_name} does not exist")
                return True
        except Exception as e:
            logger.error(f"Error deleting index: {str(e)}", exc_info=True)
            return False
    
    def search(self, query: str, size: int = 20) -> List[Dict]:
        """
        Search VehicleUser documents in Elasticsearch.
        Supports partial matching, fuzzy matching, and prefix matching.
        
        Args:
            query: Search query string
            size: Maximum number of results to return
            
        Returns:
            list: List of matching documents
        """
        # Build a query that supports:
        # 1. Full word matches (exact and fuzzy) - highest priority
        # 2. Prefix matches (for partial words like "fati" matching "fatima")
        # 3. Wildcard matches (for substring matching anywhere in the word)
        search_body = {
            "query": {
                "bool": {
                    "should": [
                        # Exact and fuzzy match (highest boost for relevance)
                        {
                            "multi_match": {
                                "query": query,
                                "fields": ["name^3", "email^3", "mobile_number^2", "vehicle_number^2"],
                                "type": "best_fields",
                                "fuzziness": "AUTO",
                                "boost": 3.0
                            }
                        },
                        # Prefix match for partial words (e.g., "fati" matches "fatima")
                        {
                            "bool": {
                                "should": [
                                    {"match_phrase_prefix": {"name": {"query": query, "boost": 2.0}}},
                                    {"match_phrase_prefix": {"email": {"query": query, "boost": 2.0}}},
                                    {"prefix": {"mobile_number": {"value": query, "boost": 1.5}}},
                                    {"prefix": {"vehicle_number": {"value": query, "boost": 1.5}}}
                                ],
                                "minimum_should_match": 1
                            }
                        },
                        # Wildcard match for substring matching (e.g., "fati" in "fatima")
                        {
                            "query_string": {
                                "query": f"*{query}*",
                                "fields": ["name^2", "email^2", "mobile_number", "vehicle_number"],
                                "default_operator": "OR",
                                "boost": 1.0
                            }
                        }
                    ],
                    "minimum_should_match": 1
                }
            },
            "size": size
        }
        
        try:
            response = self.client.search(index=self.index_name, body=search_body)
            # Handle both ES 7.x and 8.x response formats
            hits = response.get("hits", {})
            if isinstance(hits.get("total"), dict):
                # ES 8.x format
                total = hits["total"]["value"]
            else:
                # ES 7.x format
                total = hits.get("total", 0)
            
            return [hit["_source"] for hit in hits.get("hits", [])]
        except Exception as e:
            logger.error(f"Error searching Elasticsearch: {str(e)}", exc_info=True)
            return []


# Singleton instance
_es_client = None


def get_elasticsearch_client() -> ElasticsearchClient:
    """
    Get or create Elasticsearch client singleton.
    
    Returns:
        ElasticsearchClient: Singleton instance
    """
    global _es_client
    if _es_client is None:
        _es_client = ElasticsearchClient()
    return _es_client

