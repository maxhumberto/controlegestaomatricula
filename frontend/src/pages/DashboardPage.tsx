import React, { useEffect, useState } from 'react';
import Dashboard from '../components/dashboard/Dashboard';
import api from '../services/api';
import { DashboardKPIs, TurmaBalanco } from '../types';

const DashboardPage: React.FC = () => {
  const [kpis, setKpis] = useState<DashboardKPIs | null>(null);
  const [balancos, setBalancos] = useState<TurmaBalanco[]>([]);

  useEffect(() => {
    api.get('/dashboard/').then(r => setKpis(r.data));
    api.get('/dancematch/balanco-geral').then(r => setBalancos(r.data));
  }, []);

  if (!kpis) return <div style={{ padding: 40 }}>Carregando dashboard…</div>;
  return <Dashboard kpis={kpis} balancos={balancos} />;
};

export default DashboardPage;
