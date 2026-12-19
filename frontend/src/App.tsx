import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';

// Lazy pages
const LoginPage = React.lazy(() => import('./pages/LoginPage'));
const DashboardPage = React.lazy(() => import('./pages/DashboardPage'));
const AlunosPage = React.lazy(() => import('./pages/AlunosPage'));
const MatriculasPage = React.lazy(() => import('./pages/MatriculasPage'));
const TurmasPage = React.lazy(() => import('./pages/TurmasPage'));
const FinanceiroPage = React.lazy(() => import('./pages/FinanceiroPage'));
const DanceMatchPage = React.lazy(() => import('./pages/DanceMatchPage'));
const EvolucaoPage = React.lazy(() => import('./pages/EvolucaoPage'));

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />;
};

const App: React.FC = () => (
  <AuthProvider>
    <BrowserRouter>
      <React.Suspense fallback={<div style={{ padding: 40, textAlign: 'center' }}>Carregando…</div>}>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
          <Route path="/alunos" element={<ProtectedRoute><AlunosPage /></ProtectedRoute>} />
          <Route path="/matriculas" element={<ProtectedRoute><MatriculasPage /></ProtectedRoute>} />
          <Route path="/turmas" element={<ProtectedRoute><TurmasPage /></ProtectedRoute>} />
          <Route path="/financeiro" element={<ProtectedRoute><FinanceiroPage /></ProtectedRoute>} />
          <Route path="/dancematch" element={<ProtectedRoute><DanceMatchPage /></ProtectedRoute>} />
          <Route path="/evolucao" element={<ProtectedRoute><EvolucaoPage /></ProtectedRoute>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </React.Suspense>
    </BrowserRouter>
  </AuthProvider>
);

export default App;
