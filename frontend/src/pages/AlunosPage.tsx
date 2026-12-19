import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { Aluno, RiscoEvasao } from '../types';

const RISCO_ICON: Record<RiscoEvasao, string> = { baixo: '🟢', medio: '🟡', alto: '🔴' };

const AlunosPage: React.FC = () => {
  const [alunos, setAlunos] = useState<Aluno[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/alunos/').then(r => { setAlunos(r.data); setLoading(false); });
  }, []);

  if (loading) return <div style={{ padding: 40 }}>Carregando alunos…</div>;

  return (
    <div style={{ padding: 24, maxWidth: 1000, margin: '0 auto', fontFamily: '-apple-system, "Segoe UI", sans-serif' }}>
      <h1 style={{ fontSize: 20, fontWeight: 700, marginBottom: 16 }}>👤 Alunos</h1>
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14 }}>
        <thead>
          <tr style={{ background: '#f7f8fa' }}>
            {['Nome', 'CPF', 'Status', 'Papel', 'Nível', 'Risco', 'Score'].map(h => (
              <th key={h} style={{ padding: '8px 12px', textAlign: 'left', borderBottom: '1px solid #e5e7eb' }}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {alunos.map(a => (
            <tr key={a.id} style={{ borderBottom: '1px solid #e5e7eb' }}>
              <td style={{ padding: '8px 12px', fontWeight: 600 }}>{a.nome}</td>
              <td style={{ padding: '8px 12px', color: '#57606a' }}>{a.cpf}</td>
              <td style={{ padding: '8px 12px' }}>{a.status}</td>
              <td style={{ padding: '8px 12px' }}>{a.papel_danca}</td>
              <td style={{ padding: '8px 12px' }}>{a.nivel}</td>
              <td style={{ padding: '8px 12px' }}>{RISCO_ICON[a.risco_evasao]} {a.risco_evasao}</td>
              <td style={{ padding: '8px 12px', color: '#3b82d4', fontWeight: 700 }}>{a.dance_score}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default AlunosPage;
