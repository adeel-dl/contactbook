import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { vehicleUserAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import './ElasticsearchSearchScreen.css';

const ElasticsearchSearchScreen = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [totalResults, setTotalResults] = useState(0);
  const [hasSearched, setHasSearched] = useState(false);
  const [searchTime, setSearchTime] = useState(null);

  const { logout } = useAuth();
  const navigate = useNavigate();

  const performSearch = useCallback(async (query) => {
    if (!query.trim()) {
      setResults([]);
      setHasSearched(false);
      setError('');
      return;
    }

    setLoading(true);
    setError('');
    setHasSearched(true);
    const startTime = performance.now();

    try {
      const data = await vehicleUserAPI.searchElasticsearch(query.trim(), 50);
      setResults(data.results || []);
      setTotalResults(data.total || 0);
      const endTime = performance.now();
      setSearchTime((endTime - startTime).toFixed(2));
    } catch (err) {
      console.error('Elasticsearch search error:', err);
      setError(
        err.response?.data?.error ||
        err.response?.data?.message ||
        'Failed to search Elasticsearch. Please try again.'
      );
      setResults([]);
      setTotalResults(0);
    } finally {
      setLoading(false);
    }
  }, []);

  // Debounced search
  useEffect(() => {
    const timer = setTimeout(() => {
      performSearch(searchQuery);
    }, 500); // Wait 500ms after user stops typing

    return () => clearTimeout(timer);
  }, [searchQuery, performSearch]);

  const handleViewDetails = (id) => {
    navigate(`/vehicle-users/${id}/edit`);
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
  };

  return (
    <div className="es-search-container">
      <div className="es-search-header">
        <div className="header-content">
          <h1 className="page-title">Elasticsearch Search</h1>
          <p className="page-subtitle">Advanced full-text search with fuzzy matching</p>
        </div>
        <div className="header-actions">
          <button className="btn btn-secondary" onClick={() => navigate('/')}>
            Database Search
          </button>
          <button className="btn btn-secondary" onClick={() => navigate('/search-es-grid')}>
            📊 Grid View
          </button>
          <button className="btn btn-link" onClick={logout}>
            Logout
          </button>
        </div>
      </div>

      <div className="es-search-box-container">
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

        {hasSearched && !loading && !error && (
          <div className="search-stats">
            Found <strong>{totalResults}</strong> result{totalResults !== 1 ? 's' : ''}
            {searchTime && ` in ${searchTime}ms`}
          </div>
        )}
      </div>

      <div className="es-results-container">
        {loading && (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Searching Elasticsearch...</p>
          </div>
        )}

        {!loading && hasSearched && results.length === 0 && !error && (
          <div className="empty-state">
            <p>No results found for "{searchQuery}"</p>
            <p className="empty-hint">Try a different search term</p>
          </div>
        )}

        {!loading && results.length > 0 && (
          <div className="results-list">
            {results.map((item) => (
              <div key={item.id} className="result-card" onClick={() => handleViewDetails(item.id)}>
                <div className="result-header">
                  <h3 className="result-name">{item.name}</h3>
                  <span className="result-badge">{item.vehicle_number}</span>
                </div>
                <div className="result-details">
                  <div className="result-detail">
                    <span className="detail-label">Email:</span>
                    <span className="detail-value">{item.email}</span>
                  </div>
                  <div className="result-detail">
                    <span className="detail-label">Mobile:</span>
                    <span className="detail-value">{item.mobile_number}</span>
                  </div>
                  <div className="result-detail">
                    <span className="detail-label">Vehicle:</span>
                    <span className="detail-value">{item.vehicle_number}</span>
                  </div>
                  {item.created_at && (
                    <div className="result-detail">
                      <span className="detail-label">Created:</span>
                      <span className="detail-value">{formatDate(item.created_at)}</span>
                    </div>
                  )}
                </div>
                <div className="result-footer">
                  <span className="click-hint">Click to view details</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {!hasSearched && !loading && (
          <div className="welcome-state">
            <h2>🔍 Elasticsearch Search</h2>
            <p>Enter a search query above to find vehicle users</p>
            <div className="features-list">
              <h3>Features:</h3>
              <ul>
                <li>⚡ Fast full-text search</li>
                <li>🔤 Fuzzy matching (handles typos)</li>
                <li>📊 Relevance-based ranking</li>
                <li>🎯 Multi-field search (name, email, mobile, vehicle)</li>
              </ul>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ElasticsearchSearchScreen;

