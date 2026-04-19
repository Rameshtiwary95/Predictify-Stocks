import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Login    from './components/auth/Login';
import Signup   from './components/auth/Signup';
import Dashboard from './components/dashboard/Dashboard';

const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  if (loading) return <SplashScreen />;
  return isAuthenticated ? children : <Navigate to="/login" replace />;
};

const PublicRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  if (loading) return <SplashScreen />;
  return !isAuthenticated ? children : <Navigate to="/dashboard" replace />;
};

const SplashScreen = () => (
  <div className="min-h-screen bg-navy-950 flex items-center justify-center bg-grid">
    <div className="text-center">
      <div className="relative inline-block mb-6">
        <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-electric-500 to-indigo-600 flex items-center justify-center animate-float">
          <span className="font-display text-2xl font-bold text-white">S</span>
        </div>
        <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-electric-500 to-indigo-600 blur-xl opacity-40 animate-pulse-slow" />
      </div>
      <div className="flex gap-1 justify-center">
        {[0,1,2].map(i => (
          <div key={i} className="w-2 h-2 rounded-full bg-electric-500 animate-bounce"
               style={{ animationDelay: `${i * 0.15}s` }} />
        ))}
      </div>
    </div>
  </div>
);

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/"         element={<Navigate to="/dashboard" replace />} />
          <Route path="/login"    element={<PublicRoute><Login /></PublicRoute>} />
          <Route path="/signup"   element={<PublicRoute><Signup /></PublicRoute>} />
          <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="*"         element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
