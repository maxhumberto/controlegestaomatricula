import React from 'react';
import { DashboardKPIs, TurmaBalanco } from '../../types';

interface Props {
  kpis: DashboardKPIs;
  balancos: TurmaBalanco[];
}

const statusColor = (s: TurmaBalanco['status_balanco']) => {
  if (s === 'equilibrado') return '#16a34a';
  if (s === 'atencao') return '#d97706';
  return '#dc2626';
};

const KPICard: React.FC<{ label: string; value: string | number; color?: string }> = ({ label, value, color }) => (
  <div style={{
    background: '#f7f8fa', border: '1px solid #e5e7eb', borderRadius: 8,
    padding: '16px 20px', minWidth: 140, flex: 1,
  }}>
    <div style={{ fontSize: 28, fontWeight: 700, color: color || '#1f2328' }}>{value}</div>
    <div style={{ fontSize: 12, color: '#57606a', marginTop: 4 }}>{label}</div>
  </div>
);

const Dashboard: React.FC<Props> = ({ kpis, balancos }) => (
  <div style={{ fontFamily: '-apple-system, "Segoe UI", sans-serif', maxWidth: 900, margin: '0 auto', padding: 24 }}>
    <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 20 }}>💃 DanceManager — Dashboard</h1>

    {/* KPI Row */}
    <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: 28 }}>
      <KPICard label="Total de Alunos" value={kpis.total_alunos} />
      <KPICard label="Ativos" value={kpis.ativos} color="#16a34a" />
      <KPICard label="Vencendo em 7 dias" value={kpis.vencendo_7_dias} color="#d97706" />
      <KPICard label="Pagamentos Atrasados" value={kpis.pagamentos_atrasados} color="#dc2626" />
      <KPICard label="Risco de Evasão Alto" value={kpis.risco_evasao_alto} color="#7c5cd8" />
    </div>

    {/* Financial row */}
    <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: 28 }}>
      <KPICard
        label="Receita do Mês"
        value={`R$ ${kpis.receita_mes.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}`}
        color="#3b82d4"
      />
      <KPICard label="Novos Alunos no Mês" value={kpis.novos_mes} />
      <KPICard label="Cancelamentos no Mês" value={kpis.cancelamentos_mes} color="#dc2626" />
    </div>

    {/* Turma balance */}
    <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 12 }}>Equilíbrio das Turmas (DanceMatch)</h2>
    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14 }}>
      <thead>
        <tr style={{ background: '#f7f8fa' }}>
          {['Turma', 'Total', 'Líderes', 'Seguidores', '%L', '%S', 'Status'].map(h => (
            <th key={h} style={{ padding: '8px 12px', textAlign: 'left', borderBottom: '1px solid #e5e7eb' }}>{h}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {balancos.map(b => (
          <tr key={b.turma_id} style={{ borderBottom: '1px solid #e5e7eb' }}>
            <td style={{ padding: '8px 12px' }}>{b.turma_nome}</td>
            <td style={{ padding: '8px 12px' }}>{b.total}</td>
            <td style={{ padding: '8px 12px' }}>{b.lideres}</td>
            <td style={{ padding: '8px 12px' }}>{b.seguidores}</td>
            <td style={{ padding: '8px 12px' }}>{b.pct_lideres}%</td>
            <td style={{ padding: '8px 12px' }}>{b.pct_seguidores}%</td>
            <td style={{ padding: '8px 12px', fontWeight: 600, color: statusColor(b.status_balanco) }}>
              {b.status_balanco === 'equilibrado' ? '🟢' : b.status_balanco === 'atencao' ? '🟡' : '🔴'} {b.status_balanco}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);

export default Dashboard;
