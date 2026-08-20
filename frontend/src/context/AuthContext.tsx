import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { useNavigate } from 'react-router-dom';
import { User, LoginRequest } from '../types';
import api from '../services/api';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => void;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('access_token');
      const savedUser = localStorage.getItem('user');

      console.log('Initializing auth... Token exists:', !!token, 'User exists:', !!savedUser);

      if (token && savedUser) {
        try {
          const parsedUser = JSON.parse(savedUser);
          console.log('Setting user from localStorage:', parsedUser);
          setUser(parsedUser);
          
          // Don't verify token on init - trust localStorage
          // Token will be verified on actual API calls
        } catch (error) {
          console.error('Error parsing user data:', error);
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          setUser(null);
        }
      }
      
      setLoading(false);
      console.log('Auth initialization complete');
    };

    initAuth();
  }, []);

  const login = async (credentials: LoginRequest) => {
    try {
      console.log('Attempting login...', credentials.email);
      const response = await api.post('/api/auth/login', credentials);
      console.log('Login response:', response.data);
      
      const { access_token, user: userData } = response.data;

      if (!access_token || !userData) {
        throw new Error('Invalid response from server');
      }

      console.log('Saving to localStorage...');
      localStorage.setItem('access_token', access_token);
      localStorage.setItem('user', JSON.stringify(userData));
      console.log('Token saved to localStorage:', localStorage.getItem('access_token')?.substring(0, 20) + '...');
      
      console.log('Setting user state...');
      setUser(userData);
      
      // Wait a tiny bit to ensure state and localStorage are fully updated
      await new Promise(resolve => setTimeout(resolve, 100));
      
      console.log('Login successful, navigating to dashboard...');
      
      // Use React Router navigation instead of window.location
      const redirectPath = userData.role === 'ADMIN' ? '/admin/dashboard' : '/employee/dashboard';
      console.log('Navigating to:', redirectPath);
      navigate(redirectPath, { replace: true });
      
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  };

  const logout = () => {
    console.log('Logging out...');
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    setUser(null);
    navigate('/login', { replace: true });
  };

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: !!user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
