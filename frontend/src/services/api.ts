import axios from 'axios';

const API_BASE_URL =
  import.meta.env.VITE_API_URL ||
  'https://empowering-love-production-5f24.up.railway.app';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');

    console.log(
      `API Request: ${config.method?.toUpperCase()} ${config.url}`
    );
    console.log('Token exists:', !!token);

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;

      console.log(
        'Authorization header set:',
        config.headers.Authorization?.substring(0, 30) + '...'
      );
    } else {
      console.log('No token found in localStorage');
    }

    return config;
  },
  (error) => {
    console.error('Request interceptor error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => {
    console.log(
      `API Response: ${response.status} ${response.config.method?.toUpperCase()} ${response.config.url}`
    );

    return response;
  },
  (error) => {
    const status = error.response?.status;
    const url = error.config?.url || '';

    console.error(
      `API Error: ${status} ${error.config?.method?.toUpperCase()} ${url}`
    );

    // Only redirect to login on 401 for actual API calls
    if (status === 401) {
      // Don't redirect on /me failures - let the app handle it
      if (
        !url.includes('/api/auth/login') &&
        !url.includes('/api/auth/me')
      ) {
        console.log(
          'API call unauthorized, clearing auth and redirecting to login'
        );

        localStorage.removeItem('access_token');
        localStorage.removeItem('user');

        if (window.location.pathname !== '/login') {
          window.location.href = '/login';
        }
      } else {
        console.log('Auth endpoint 401 - not redirecting');
      }
    }

    return Promise.reject(error);
  }
);

export default api;