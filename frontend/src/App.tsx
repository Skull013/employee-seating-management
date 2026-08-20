import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import LoginPage from './pages/LoginPage';
import AdminDashboard from './pages/admin/Dashboard';
import AdminEmployees from './pages/admin/Employees';
import AdminSeating from './pages/admin/Seating';
import AdminAIAssistant from './pages/admin/AIAssistant';
import AdminActivity from './pages/admin/Activity';
import AdminNotifications from './pages/admin/Notifications';
import EmployeeDashboard from './pages/employee/Dashboard';
import EmployeeSeat from './pages/employee/Seat';
import EmployeeNotifications from './pages/employee/Notifications';
import EmployeeHistory from './pages/employee/History';

const ProtectedRoute = ({ children, requiredRole }: { children: React.ReactNode; requiredRole?: 'ADMIN' | 'EMPLOYEE' }) => {
  const { user, isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="text-slate-600">Loading...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRole && user?.role !== requiredRole) {
    return <Navigate to={user?.role === 'ADMIN' ? '/admin/dashboard' : '/employee/dashboard'} replace />;
  }

  return <>{children}</>;
};

const AppRoutes = () => {
  const { user, isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="text-slate-600">Loading...</div>
      </div>
    );
  }

  return (
    <Routes>
      <Route
        path="/login"
        element={
          isAuthenticated ? (
            <Navigate to={user?.role === 'ADMIN' ? '/admin/dashboard' : '/employee/dashboard'} replace />
          ) : (
            <LoginPage />
          )
        }
      />

      {/* Admin Routes */}
      <Route
        path="/admin/dashboard"
        element={
          <ProtectedRoute requiredRole="ADMIN">
            <AdminDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/employees"
        element={
          <ProtectedRoute requiredRole="ADMIN">
            <AdminEmployees />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/seating"
        element={
          <ProtectedRoute requiredRole="ADMIN">
            <AdminSeating />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/ai-assistant"
        element={
          <ProtectedRoute requiredRole="ADMIN">
            <AdminAIAssistant />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/activity"
        element={
          <ProtectedRoute requiredRole="ADMIN">
            <AdminActivity />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/notifications"
        element={
          <ProtectedRoute requiredRole="ADMIN">
            <AdminNotifications />
          </ProtectedRoute>
        }
      />

      {/* Employee Routes */}
      <Route
        path="/employee/dashboard"
        element={
          <ProtectedRoute requiredRole="EMPLOYEE">
            <EmployeeDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/employee/seat"
        element={
          <ProtectedRoute requiredRole="EMPLOYEE">
            <EmployeeSeat />
          </ProtectedRoute>
        }
      />
      <Route
        path="/employee/notifications"
        element={
          <ProtectedRoute requiredRole="EMPLOYEE">
            <EmployeeNotifications />
          </ProtectedRoute>
        }
      />
      <Route
        path="/employee/history"
        element={
          <ProtectedRoute requiredRole="EMPLOYEE">
            <EmployeeHistory />
          </ProtectedRoute>
        }
      />

      {/* Default redirect */}
      <Route
        path="/"
        element={
          <Navigate to={isAuthenticated ? (user?.role === 'ADMIN' ? '/admin/dashboard' : '/employee/dashboard') : '/login'} replace />
        }
      />
    </Routes>
  );
};

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
