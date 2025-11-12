import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { elasticsearchAPI } from '../services/elasticsearch';
import { useAuth } from '../contexts/AuthContext';
import './ElasticsearchGridScreen.css';

const ElasticsearchGridScreen = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [totalResults, setTotalResults] = useState(0);
  const [searchTime, setSearchTime] = useState(null);
  const [esAccessible, setEsAccessible] = useState(true);

  const { logout } = useAuth();
  const navigate = useNavigate();

  const loadData = useCallback(async (query = '') => {
    setLoading(true);
    setError('');
    const startTime = performance.now();

    try {
      const data = await elasticsearchAPI.search(query.trim(), 100);
      setResults(data.results || []);
      setTotalResults(data.total || 0);
      const endTime = performance.now();
      setSearchTime((endTime - startTime).toFixed(2));
    } catch (err) {
      console.error('Elasticsearch error:', err);
      console.error('Error details:', {
        message: err.message,
        response: err.response?.data,
        status: err.response?.status,
        config: err.config,
      });
      
      let errorMessage = 'Failed to connect to Elasticsearch.';
      if (err.response?.status === 404) {
        errorMessage = 'Elasticsearch index not found. Please sync data to Elasticsearch first.';
      } else if (err.response?.status === 0 || err.code === 'ERR_NETWORK') {
        errorMessage = 'Cannot connect to Elasticsearch. Please check if Elasticsearch is running on port 9200.';
      } else if (err.response?.data?.error) {
        errorMessage = `Elasticsearch error: ${err.response.data.error.reason || err.response.data.error.type || 'Unknown error'}`;
      } else if (err.message) {
        errorMessage = `Error: ${err.message}`;
      }
      
      setError(errorMessage);
      setResults([]);
      setTotalResults(0);
    } finally {
      setLoading(false);
    }
  }, []);

  const checkElasticsearch = useCallback(async () => {
    try {
      const health = await elasticsearchAPI.healthCheck();
      setEsAccessible(health.accessible);
      if (!health.accessible) {
        setError(`Elasticsearch not accessible: ${health.error || 'Connection failed'}`);
      }
    } catch (err) {
      console.error('Health check error:', err);
      setEsAccessible(false);
    }
  }, []);

  // Load initial data
  useEffect(() => {
    checkElasticsearch();
    loadData('');
  }, [checkElasticsearch, loadData]);

  // Debounced search
  useEffect(() => {
    const timer = setTimeout(() => {
      loadData(searchQuery);
    }, 500);

    return () => clearTimeout(timer);
  }, [searchQuery, loadData]);

  const handleViewDetails = (id) => {
    navigate(`/edit/${id}`);
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    try {
      return new Date(dateString).toLocaleDateString();
    } catch {
      return dateString;
    }
  };

  return (
    <div className="es-grid-container">
      <div className="es-grid-header">
        <div className="header-content">
          <h1 className="page-title">Elasticsearch Grid View</h1>
          <p className="page-subtitle">Direct Elasticsearch connection - Grid layout</p>
        </div>
        <div className="header-actions">
          <button className="btn btn-secondary" onClick={() => navigate('/')}>
            Database Search
          </button>
          <button className="btn btn-secondary" onClick={() => navigate('/search-es')}>
            ES List View
          </button>
          <button className="btn btn-link" onClick={logout}>
            Logout
          </button>
        </div>
      </div>

      <div className="es-grid-search-container">
        <div className="search-box-wrapper">
          <input
            type="text"
            className="search-input"
            placeholder="Search by name, email, mobile, or vehicle number..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            autoFocus
          />
          {loading && <div className="search-loader">Searching...</div>}
        </div>

        {error && (
          <div className="error-banner">
            <strong>Error:</strong> {error}
          </div>
        )}

        {!loading && (
          <div className="search-stats">
            Showing <strong>{results.length}</strong> of <strong>{totalResults}</strong> result{totalResults !== 1 ? 's' : ''}
            {searchTime && ` (${searchTime}ms)`}
            {!esAccessible && <span className="warning-badge">⚠ ES Connection Issue</span>}
          </div>
        )}
      </div>

      <div className="es-grid-content">
        {loading && (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading from Elasticsearch...</p>
          </div>
        )}

        {!loading && results.length === 0 && !error && (
          <div className="empty-state">
            <p>No results found</p>
            <p className="empty-hint">
              {searchQuery ? `Try a different search term` : 'No data in Elasticsearch'}
            </p>
          </div>
        )}

        {!loading && results.length > 0 && (
          <div className="grid-layout">
            {results.map((item) => (
              <div
                key={item.id}
                className="grid-card"
                onClick={() => handleViewDetails(item.id)}
              >
                <div className="card-header">
                  <h3 className="card-name">{item.name}</h3>
                  <span className="card-badge">{item.vehicle_number}</span>
                </div>
                <div className="card-body">
                  <div className="card-field">
                    <span className="field-icon">📧</span>
                    <div className="field-content">
                      <span className="field-label">Email</span>
                      <span className="field-value">{item.email}</span>
                    </div>
                  </div>
                  <div className="card-field">
                    <span className="field-icon">📱</span>
                    <div className="field-content">
                      <span className="field-label">Mobile</span>
                      <span className="field-value">{item.mobile_number}</span>
                    </div>
                  </div>
                  <div className="card-field">
                    <span className="field-icon">🚗</span>
                    <div className="field-content">
                      <span className="field-label">Vehicle</span>
                      <span className="field-value">{item.vehicle_number}</span>
                    </div>
                  </div>
                  {item.created_at && (
                    <div className="card-field">
                      <span className="field-icon">📅</span>
                      <div className="field-content">
                        <span className="field-label">Created</span>
                        <span className="field-value">{formatDate(item.created_at)}</span>
                      </div>
                    </div>
                  )}
                </div>
                <div className="card-footer">
                  <span className="click-hint">Click to view details</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ElasticsearchGridScreen;

