import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { vehicleUserAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import './VehicleUserListScreen.css';

const VehicleUserListScreen = () => {
  const [vehicleUsers, setVehicleUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [nextPage, setNextPage] = useState(null);
  const [loadingMore, setLoadingMore] = useState(false);
  const [menuVisible, setMenuVisible] = useState({});

  const { logout } = useAuth();
  const navigate = useNavigate();

  const loadVehicleUsers = useCallback(async (page = 1, search = '') => {
    try {
      const params = { page };
      if (search.trim()) {
        params.search = search.trim();
      }

      const data = await vehicleUserAPI.getAll(params);
      
      if (page === 1) {
        setVehicleUsers(data.results || []);
      } else {
        setVehicleUsers((prev) => [...prev, ...(data.results || [])]);
      }

      setNextPage(data.next ? page + 1 : null);
    } catch (error) {
      console.error('Error loading vehicle users:', error);
      alert('Failed to load vehicle users. Please try again.');
    } finally {
      setLoading(false);
      setRefreshing(false);
      setLoadingMore(false);
    }
  }, []);

  useEffect(() => {
    loadVehicleUsers(1, searchQuery);
  }, [searchQuery]);

  const handleRefresh = () => {
    setRefreshing(true);
    loadVehicleUsers(1, searchQuery);
  };

  const handleLoadMore = () => {
    if (nextPage && !loadingMore) {
      setLoadingMore(true);
      loadVehicleUsers(nextPage, searchQuery);
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this vehicle user?')) {
      try {
        await vehicleUserAPI.delete(id);
        setVehicleUsers((prev) => prev.filter((user) => user.id !== id));
      } catch (error) {
        alert('Failed to delete vehicle user.');
      }
    }
  };

  const toggleMenu = (id) => {
    setMenuVisible((prev) => ({
      ...prev,
      [id]: !prev[id],
    }));
  };

  if (loading && vehicleUsers.length === 0) {
    return (
      <div className="center-container">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="list-container">
      <div className="header">
        <h1 className="header-title">Vehicle Users</h1>
        <div className="header-actions">
          <button 
            className="btn btn-secondary" 
            onClick={() => navigate('/search-es')}
            title="Elasticsearch List View"
          >
            🔍 ES List
          </button>
          <button 
            className="btn btn-secondary" 
            onClick={() => navigate('/search-es-grid')}
            title="Elasticsearch Grid View"
          >
            📊 ES Grid
          </button>
          <button className="icon-btn" onClick={logout} title="Logout">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
              <polyline points="16 17 21 12 16 7"></polyline>
              <line x1="21" y1="12" x2="9" y2="12"></line>
            </svg>
          </button>
        </div>
      </div>

      <div className="searchbar-container">
        <input
          type="text"
          className="searchbar"
          placeholder="Search by name, email, mobile, or vehicle number"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
      </div>

      <div className="list-content">
        {vehicleUsers.length === 0 ? (
          <div className="empty-container">
            <p className="empty-text">No vehicle users found</p>
          </div>
        ) : (
          <>
            {vehicleUsers.map((item) => (
              <div key={item.id} className="card">
                <div className="card-content">
                  <div className="card-header">
                    <div className="card-title">
                      <h3 className="name">{item.name}</h3>
                      <span className="chip">{item.vehicle_number}</span>
                    </div>
                    <div className="menu-container">
                      <button
                        className="icon-btn"
                        onClick={() => toggleMenu(item.id)}
                        title="More options"
                      >
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                          <circle cx="12" cy="12" r="1"></circle>
                          <circle cx="12" cy="5" r="1"></circle>
                          <circle cx="12" cy="19" r="1"></circle>
                        </svg>
                      </button>
                      {menuVisible[item.id] && (
                        <div className="menu">
                          <button
                            className="menu-item"
                            onClick={() => {
                              toggleMenu(item.id);
                              navigate(`/edit/${item.id}`);
                            }}
                          >
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                              <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                              <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                            </svg>
                            Edit
                          </button>
                          <button
                            className="menu-item"
                            onClick={() => {
                              toggleMenu(item.id);
                              handleDelete(item.id);
                            }}
                          >
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                              <polyline points="3 6 5 6 21 6"></polyline>
                              <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                            </svg>
                            Delete
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                  <p className="email">{item.email}</p>
                  <p className="mobile">{item.mobile_number}</p>
                </div>
              </div>
            ))}
            {loadingMore && (
              <div className="footer">
                <div className="spinner"></div>
              </div>
            )}
            {nextPage && !loadingMore && (
              <div className="footer">
                <button className="btn btn-outline" onClick={handleLoadMore}>
                  Load More
                </button>
              </div>
            )}
          </>
        )}
      </div>

      <button
        className="fab"
        onClick={() => navigate('/add')}
        title="Add Vehicle User"
      >
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
          <line x1="12" y1="5" x2="12" y2="19"></line>
          <line x1="5" y1="12" x2="19" y2="12"></line>
        </svg>
      </button>
    </div>
  );
};

export default VehicleUserListScreen;

