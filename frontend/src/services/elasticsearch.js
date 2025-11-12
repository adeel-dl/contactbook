/**
 * Direct Elasticsearch client for frontend.
 * Uses Vite proxy to avoid CORS issues.
 * Note: In production, this should be proxied through backend for security.
 */
import axios from 'axios';

// Elasticsearch configuration
// Use Vite proxy (/es) to avoid CORS issues
const ES_INDEX = import.meta.env.VITE_ELASTICSEARCH_INDEX || 'vehicle_users';
const ES_BASE_URL = '/es'; // Use Vite proxy instead of direct connection

/**
 * Direct Elasticsearch API client
 */
export const elasticsearchAPI = {
  /**
   * Search vehicle users directly in Elasticsearch
   */
  async search(query = '', size = 50) {
    try {
      const searchBody = {
        query: {
          bool: {
            should: [
              // Exact and fuzzy match
              {
                multi_match: {
                  query: query,
                  fields: ['name^3', 'email^3', 'mobile_number^2', 'vehicle_number^2'],
                  type: 'best_fields',
                  fuzziness: 'AUTO',
                  boost: 3.0,
                },
              },
              // Prefix match
              {
                bool: {
                  should: [
                    { match_phrase_prefix: { name: { query: query, boost: 2.0 } } },
                    { match_phrase_prefix: { email: { query: query, boost: 2.0 } } },
                    { prefix: { mobile_number: { value: query, boost: 1.5 } } },
                    { prefix: { vehicle_number: { value: query, boost: 1.5 } } },
                  ],
                  minimum_should_match: 1,
                },
              },
              // Wildcard match
              {
                query_string: {
                  query: `*${query}*`,
                  fields: ['name^2', 'email^2', 'mobile_number', 'vehicle_number'],
                  default_operator: 'OR',
                  boost: 1.0,
                },
              },
            ],
            minimum_should_match: query ? 1 : 0, // If no query, show all
          },
        },
        size: size,
        sort: [{ created_at: { order: 'desc' } }],
      };

      // If no query, use match_all
      if (!query.trim()) {
        searchBody.query = {
          match_all: {},
        };
      }

      const response = await axios.post(
        `${ES_BASE_URL}/${ES_INDEX}/_search`,
        searchBody,
        {
          headers: {
            'Content-Type': 'application/json',
          },
          timeout: 10000, // 10 second timeout
        }
      );

      const hits = response.data.hits || {};
      const total = typeof hits.total === 'object' ? hits.total.value : hits.total || 0;
      const results = (hits.hits || []).map((hit) => hit._source);

      return {
        results,
        total,
        took: response.data.took,
      };
    } catch (error) {
      console.error('Elasticsearch search error:', error);
      throw error;
    }
  },

  /**
   * Get all vehicle users (no search query)
   */
  async getAll(size = 50) {
    return this.search('', size);
  },

  /**
   * Check if Elasticsearch is accessible
   */
  async healthCheck() {
    try {
      const response = await axios.get(`${ES_BASE_URL}/_cluster/health`);
      return {
        status: response.data.status,
        accessible: true,
      };
    } catch (error) {
      console.error('Elasticsearch health check failed:', error);
      return {
        status: 'unknown',
        accessible: false,
        error: error.response?.data?.error?.reason || error.message,
      };
    }
  },
};

