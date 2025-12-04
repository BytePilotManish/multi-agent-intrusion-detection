import { createContext, useContext, useState, useEffect } from 'react';
import { apiMethods } from '../hooks/useApi';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    // Check if user is already logged in
    const token = localStorage.getItem('token');
    const savedUser = localStorage.getItem('user');
    
    if (token && savedUser) {
      try {
        setUser(JSON.parse(savedUser));
        setIsAuthenticated(true);
      } catch (err) {
        console.error('Error parsing saved user:', err);
        localStorage.removeItem('token');
        localStorage.removeItem('user');
      }
    }
    setLoading(false);
  }, []);

  const login = async (credentials) => {
    try {
      // Try backend API first
      const response = await apiMethods.login(credentials);
      
      if (response.token) {
        localStorage.setItem('token', response.token);
        localStorage.setItem('user', JSON.stringify(response.user || { username: credentials.username }));
        
        setUser(response.user || { username: credentials.username });
        setIsAuthenticated(true);
        return { success: true };
      }
      
      return { success: false, error: 'Invalid credentials' };
    } catch (error) {
      // Log the actual error for debugging
      console.error('Login API error:', error);
      console.error('Error details:', {
        message: error.message,
        response: error.response?.data,
        status: error.response?.status,
        credentials: { username: credentials.username, hasPassword: !!credentials.password }
      });
      
      // Fallback: Demo login without backend
      console.log('Backend not available, using demo login');
      console.log('Credentials received:', { username: credentials.username, password: credentials.password ? '***' : 'empty' });
      
      // Demo credentials: admin/admin
      if (credentials.username === 'admin' && credentials.password === 'admin') {
        console.log('Demo login successful');
        const demoToken = 'demo-token-' + Date.now();
        const demoUser = { username: 'admin', role: 'admin' };
        
        localStorage.setItem('token', demoToken);
        localStorage.setItem('user', JSON.stringify(demoUser));
        
        setUser(demoUser);
        setIsAuthenticated(true);
        return { success: true };
      }
      
      console.log('Demo login failed - invalid credentials');
      return { 
        success: false, 
        error: error.response?.data?.detail || error.message || 'Invalid credentials. Use admin/admin for demo.' 
      };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
    setIsAuthenticated(false);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

// Export AuthContext for direct access if needed
export { AuthContext };

