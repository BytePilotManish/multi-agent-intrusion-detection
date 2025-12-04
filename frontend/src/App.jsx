import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import Alerts from './pages/Alerts';
import Agents from './pages/Agents';
import Logs from './pages/Logs';
import Settings from './pages/Settings';
import Users from './pages/Users';
import Login from './pages/Login';
import './index.css';

const PrivateRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-cyber-dark flex items-center justify-center">
        <div className="text-cyber-cyan animate-pulse">Loading...</div>
      </div>
    );
  }

  return isAuthenticated ? children : <Navigate to="/login" />;
};

const AppLayout = ({ children }) => {
  const [alertCount, setAlertCount] = useState(0);

  // Simulate alert count (in real app, fetch from API)
  useEffect(() => {
    const interval = setInterval(() => {
      setAlertCount(Math.floor(Math.random() * 10));
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex h-screen bg-cyber-dark">
      <Sidebar />
      <div className="flex-1 flex flex-col ml-64">
        <Navbar alertCount={alertCount} />
        <main className="flex-1 overflow-y-auto mt-16">
          {children}
        </main>
      </div>
    </div>
  );
};

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/" element={
              <PrivateRoute>
                <AppLayout>
                  <Dashboard />
                </AppLayout>
              </PrivateRoute>
            }
          />
          <Route
            path="/alerts" element={
              <PrivateRoute>
                <AppLayout>
                  <Alerts />
                </AppLayout>
              </PrivateRoute>
            }
          />
          <Route
            path="/agents" element={
              <PrivateRoute>
                <AppLayout>
                  <Agents />
                </AppLayout>
              </PrivateRoute>
            }
          />
          <Route
            path="/logs" element={
              <PrivateRoute>
                <AppLayout>
                  <Logs />
                </AppLayout>
              </PrivateRoute>
            }
          />
          <Route
            path="/settings" element={
              <PrivateRoute>
                <AppLayout>
                  <Settings />
                </AppLayout>
              </PrivateRoute>
            }
          />
          <Route
            path="/users" element={
              <PrivateRoute>
                <AppLayout>
                  <Users />
                </AppLayout>
              </PrivateRoute>
            }
          />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;

