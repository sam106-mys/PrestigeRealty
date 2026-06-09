import axios from 'axios';
import { clearSession } from './auth.js';

export const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || '/api' });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 || error.response?.status === 403) {
      if (window.location.pathname.startsWith('/admin')) {
        clearSession();
        window.location.assign('/login');
      }
    }
    return Promise.reject(error);
  }
);

export const login = (data) => api.post('/auth/login', data).then((r) => r.data);
export const register = (data) => api.post('/auth/register', data).then((r) => r.data);
export const getCurrentUser = () => api.get('/auth/me').then((r) => r.data);
export const getProperties = () => api.get('/properties').then((r) => r.data.content || []);
export const getPropertiesPage = (page) => api.get('/properties', { params: { page, size: 20 } }).then((r) => r.data);
export const searchProperties = (params) => api.get('/properties/search', { params }).then((r) => r.data.content || []);
export const getProperty = (id) => api.get(`/properties/${id}`).then((r) => r.data);
export const createProperty = (data) => api.post('/properties', data).then((r) => r.data);
export const deleteProperty = (id) => api.delete(`/properties/${id}`);
export const uploadImage = (propertyId, formData) => api.post(`/properties/${propertyId}/images`, formData).then((r) => r.data);
export const deleteImage = (propertyId, imageId) => api.delete(`/properties/${propertyId}/images/${imageId}`);
export const saveProperty = (propertyId) => api.post(`/saved/${propertyId}`);
export const unsaveProperty = (propertyId) => api.delete(`/saved/${propertyId}`);
export const listSaved = () => api.get('/saved').then((r) => r.data);
export const submitInquiry = (data) => api.post('/inquiries', data).then((r) => r.data);
export const listInquiries = (page = 0) => api.get('/inquiries', { params: { page, size: 10 } }).then((r) => r.data);
export const updateInquiryStatus = (id, status) => api.put(`/inquiries/${id}/status`, null, { params: { status } }).then((r) => r.data);
export const dashboard = () => api.get('/admin/dashboard').then((r) => r.data);
