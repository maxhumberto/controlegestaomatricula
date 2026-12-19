export type PapelDanca = 'lider' | 'seguidor' | 'ambos';
export type NivelAluno = 'iniciante' | 'basico' | 'intermediario' | 'avancado' | 'profissional';
export type StatusAluno = 'ativo' | 'inativo' | 'trancado';
export type StatusMatricula = 'ativa' | 'renovada' | 'cancelada' | 'trancada' | 'vencida';
export type StatusPagamento = 'pendente' | 'pago' | 'atrasado' | 'cancelado' | 'estornado';
export type FormaPagamento = 'pix' | 'cartao_credito' | 'cartao_debito' | 'dinheiro' | 'boleto';
export type ModalidadeDanca = 'forro' | 'samba_gafieira' | 'bolero' | 'zouk' | 'salsa' | 'bachata' | 'tango' | 'sertanejo' | 'outro';
export type RiscoEvasao = 'baixo' | 'medio' | 'alto';
export type RolePerfil = 'admin' | 'recepcao' | 'professor' | 'aluno';

export interface Aluno {
  id: number;
  nome: string;
  cpf: string;
  email?: string;
  telefone?: string;
  status: StatusAluno;
  papel_danca: PapelDanca;
  nivel: NivelAluno;
  risco_evasao: RiscoEvasao;
  dance_score: number;
}

export interface Matricula {
  id: number;
  aluno_id: number;
  plano_id: number;
  turma_id?: number;
  parceiro_id?: number;
  status: StatusMatricula;
  data_inicio: string;
  data_fim: string;
  valor_negociado?: number;
}

export interface Plano {
  id: number;
  nome: string;
  aulas_por_semana: number;
  duracao_dias: number;
  valor: number;
  e_casal: boolean;
  e_avulso: boolean;
  e_personal: boolean;
  ativo: boolean;
}

export interface Turma {
  id: number;
  nome: string;
  modalidade: ModalidadeDanca;
  professor_id: number;
  dias_semana: string;
  horario_inicio: string;
  horario_fim: string;
  sala: string;
  capacidade_maxima: number;
  nivel: NivelAluno;
  ativa: boolean;
}

export interface Pagamento {
  id: number;
  aluno_id: number;
  valor: number;
  valor_total: number;
  status: StatusPagamento;
  data_vencimento: string;
  data_pagamento?: string;
  forma_pagamento?: FormaPagamento;
  referencia_mes?: string;
}

export interface DashboardKPIs {
  total_alunos: number;
  ativos: number;
  vencendo_7_dias: number;
  pagamentos_atrasados: number;
  receita_mes: number;
  novos_mes: number;
  cancelamentos_mes: number;
  risco_evasao_alto: number;
}

export interface TurmaBalanco {
  turma_id: number;
  turma_nome: string;
  total: number;
  lideres: number;
  seguidores: number;
  pct_lideres: number;
  pct_seguidores: number;
  desequilibrio: number;
  status_balanco: 'equilibrado' | 'atencao' | 'critico';
}

export interface ParRecomendado {
  aluno_id: number;
  nome: string;
  nivel: NivelAluno;
  score: number;
}
