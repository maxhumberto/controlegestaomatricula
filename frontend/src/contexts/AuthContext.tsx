import React, { createContext, useContext, useState, useCallback } from 'react';
import api from '../services/api';

interface AuthUser {
  id: number;
  email: string;
  perfil: string;
  token: string;
}

interface AuthContextType {
  user: AuthUser | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<AuthUser | null>(() => {
    const token = localStorage.getItem('token');
    const perfil = localStorage.getItem('perfil');
    if (token && perfil) return { id: 0, email: '', perfil, token };
    return null;
  });

  const login = useCallback(async (email: string, password: string) => {
    const params = new URLSearchParams();
    params.append('username', email);
    params.append('password', password);
    const { data } = await api.post('/auth/login', params);
    localStorage.setItem('token', data.access_token);
    localStorage.setItem('perfil', data.perfil);
    setUser({ id: 0, email, perfil: data.perfil, token: data.access_token });
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('token');
    localStorage.removeItem('perfil');
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated: !!user }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
};
