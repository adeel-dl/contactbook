import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { vehicleUserAPI } from '../services/api';
import './EditVehicleUserScreen.css';

const EditVehicleUserScreen = () => {
  const { id } = useParams();
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    mobile_number: '',
    vehicle_number: '',
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [errors, setErrors] = useState({});
  const navigate = useNavigate();

  useEffect(() => {
    loadVehicleUser();
  }, [id]);

  const loadVehicleUser = async () => {
    try {
      const data = await vehicleUserAPI.getById(id);
      setFormData({
        name: data.name || '',
        email: data.email || '',
        mobile_number: data.mobile_number || '',
        vehicle_number: data.vehicle_number || '',
      });
    } catch (error) {
      console.error('Error loading vehicle user:', error);
      alert('Failed to load vehicle user.');
      navigate('/');
    } finally {
      setLoading(false);
    }
  };

  const validateForm = () => {
    const newErrors = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Name is required';
    }

    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email';
    }

    if (!formData.mobile_number.trim()) {
      newErrors.mobile_number = 'Mobile number is required';
    } else if (!/^\d{7,15}$/.test(formData.mobile_number.replace(/[\s\-\(\)\+]/g, ''))) {
      newErrors.mobile_number = 'Please enter a valid mobile number (7-15 digits)';
    }

    if (!formData.vehicle_number.trim()) {
      newErrors.vehicle_number = 'Vehicle number is required';
    } else if (!/^[A-Z0-9]{4,15}$/i.test(formData.vehicle_number.replace(/[\s\-]/g, ''))) {
      newErrors.vehicle_number = 'Please enter a valid vehicle number (alphanumeric, 4-15 chars)';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateForm()) {
      return;
    }

    setSaving(true);

    try {
      // Normalize data
      const normalizedData = {
        name: formData.name.trim(),
        email: formData.email.trim().toLowerCase(),
        mobile_number: formData.mobile_number.replace(/[\s\-\(\)\+]/g, ''),
        vehicle_number: formData.vehicle_number.replace(/[\s\-]/g, '').toUpperCase(),
      };

      await vehicleUserAPI.update(id, normalizedData);
      alert('Vehicle user updated successfully');
      navigate('/');
    } catch (error) {
      console.error('Error updating vehicle user:', error);
      const errorMessage =
        error.response?.data?.email?.[0] ||
        error.response?.data?.vehicle_number?.[0] ||
        error.response?.data?.detail ||
        'Failed to update vehicle user. Please try again.';
      alert(errorMessage);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="center-container">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="form-container">
      <div className="form-card">
        <h1 className="form-title">Edit Vehicle User</h1>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="name">Name *</label>
            <input
              id="name"
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              disabled={saving}
              className={errors.name ? 'error' : ''}
            />
            {errors.name && <span className="error-text">{errors.name}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="email">Email *</label>
            <input
              id="email"
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              disabled={saving}
              autoCapitalize="none"
              className={errors.email ? 'error' : ''}
            />
            {errors.email && <span className="error-text">{errors.email}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="mobile_number">Mobile Number *</label>
            <input
              id="mobile_number"
              type="tel"
              value={formData.mobile_number}
              onChange={(e) => setFormData({ ...formData, mobile_number: e.target.value })}
              disabled={saving}
              className={errors.mobile_number ? 'error' : ''}
            />
            {errors.mobile_number && <span className="error-text">{errors.mobile_number}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="vehicle_number">Vehicle Number *</label>
            <input
              id="vehicle_number"
              type="text"
              value={formData.vehicle_number}
              onChange={(e) => setFormData({ ...formData, vehicle_number: e.target.value })}
              disabled={saving}
              style={{ textTransform: 'uppercase' }}
              className={errors.vehicle_number ? 'error' : ''}
            />
            {errors.vehicle_number && <span className="error-text">{errors.vehicle_number}</span>}
          </div>

          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? 'Updating...' : 'Update'}
            </button>
            <button
              type="button"
              className="btn btn-outline"
              onClick={() => navigate('/')}
              disabled={saving}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default EditVehicleUserScreen;

