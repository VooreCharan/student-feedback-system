import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  }
});

// Auth API endpoints
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  checkSession: () => api.get('/auth/check-session'),
};

// Teacher API endpoints
export const teacherAPI = {
  getAll: () => api.get('/teachers'),
  getById: (id) => api.get(`/teachers/${id}`),
  create: (data) => api.post('/teachers', data),
};

// Feedback API endpoints
export const feedbackAPI = {
  generateQuestions: (teacherId) => 
    api.post('/feedback/generate-questions', { teacher_id: teacherId }),
  submitMCQ: (data) => api.post('/feedback/submit-mcq', data),
  submitText: (data) => api.post('/feedback/submit-text', data),
  submitVoice: (formData) => 
    api.post('/feedback/submit-voice', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
};

// Analytics API endpoints
export const analyticsAPI = {
  getTeacherReport: (teacherId) => api.get(`/analytics/report/${teacherId}`),
  emailReport: (teacherId) => api.post(`/analytics/email-report/${teacherId}`),
  getDashboardStats: () => api.get('/analytics/dashboard-stats'),
};

// Error interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - clear session
      localStorage.removeItem('session_token');
      localStorage.removeItem('username');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

export default api;
