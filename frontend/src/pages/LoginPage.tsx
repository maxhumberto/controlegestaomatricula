import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      await login(email, password);
      navigate('/');
    } catch {
      setError('E-mail ou senha inválidos.');
    }
  };

  return (
    <div style={{
      minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center',
      background: '#f7f8fa', fontFamily: '-apple-system, "Segoe UI", sans-serif',
    }}>
      <form onSubmit={handleSubmit} style={{
        background: '#fff', border: '1px solid #e5e7eb', borderRadius: 12,
        padding: '40px 36px', width: 360, boxSizing: 'border-box',
      }}>
        <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 8, textAlign: 'center' }}>💃 DanceManager</h1>
        <p style={{ color: '#57606a', textAlign: 'center', marginBottom: 24, fontSize: 14 }}>
          Sistema de Gestão — Escola de Dança de Salão
        </p>
        {error && <p style={{ color: '#dc2626', marginBottom: 16, fontSize: 13 }}>{error}</p>}
        <label style={{ display: 'block', marginBottom: 4, fontSize: 13, fontWeight: 600 }}>E-mail</label>
        <input
          type="email" value={email} onChange={e => setEmail(e.target.value)} required
          style={{ width: '100%', padding: '8px 12px', border: '1px solid #e5e7eb', borderRadius: 6, marginBottom: 16, boxSizing: 'border-box' }}
        />
        <label style={{ display: 'block', marginBottom: 4, fontSize: 13, fontWeight: 600 }}>Senha</label>
        <input
          type="password" value={password} onChange={e => setPassword(e.target.value)} required
          style={{ width: '100%', padding: '8px 12px', border: '1px solid #e5e7eb', borderRadius: 6, marginBottom: 24, boxSizing: 'border-box' }}
        />
        <button type="submit" style={{
          width: '100%', padding: '10px', background: '#3b82d4', color: '#fff',
          border: 'none', borderRadius: 6, fontWeight: 700, fontSize: 15, cursor: 'pointer',
        }}>
          Entrar
        </button>
      </form>
    </div>
  );
};

export default LoginPage;
