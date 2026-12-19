"""
DanceManager — SQLAlchemy Models
All 10 modules: Alunos, Matrículas, Planos, Turmas, Financeiro,
Frequência, Parceiros/DanceMatch, Evolução, Notificações, Usuários.
"""
import enum
from datetime import date, datetime
from typing import Optional

from sqlalchemy import (
    BigInteger, Boolean, Column, Date, DateTime, Enum, Float,
    ForeignKey, Integer, Numeric, String, Text, UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


# ─────────────────────────── ENUMS ───────────────────────────────────────────

class RolePerfil(str, enum.Enum):
    admin = "admin"
    recepcao = "recepcao"
    professor = "professor"
    aluno = "aluno"


class StatusAluno(str, enum.Enum):
    ativo = "ativo"
    inativo = "inativo"
    trancado = "trancado"


class StatusMatricula(str, enum.Enum):
    ativa = "ativa"
    renovada = "renovada"
    cancelada = "cancelada"
    trancada = "trancada"
    vencida = "vencida"


class PapelDanca(str, enum.Enum):
    lider = "lider"
    seguidor = "seguidor"
    ambos = "ambos"


class NivelAluno(str, enum.Enum):
    iniciante = "iniciante"
    basico = "basico"
    intermediario = "intermediario"
    avancado = "avancado"
    profissional = "profissional"


class StatusPagamento(str, enum.Enum):
    pendente = "pendente"
    pago = "pago"
    atrasado = "atrasado"
    cancelado = "cancelado"
    estornado = "estornado"


class FormaPagamento(str, enum.Enum):
    pix = "pix"
    cartao_credito = "cartao_credito"
    cartao_debito = "cartao_debito"
    dinheiro = "dinheiro"
    boleto = "boleto"


class RiscoEvasao(str, enum.Enum):
    baixo = "baixo"
    medio = "medio"
    alto = "alto"


class ModalidadeDanca(str, enum.Enum):
    forro = "forro"
    samba_gafieira = "samba_gafieira"
    bolero = "bolero"
    zouk = "zouk"
    salsa = "salsa"
    bachata = "bachata"
    tango = "tango"
    sertanejo = "sertanejo"
    outro = "outro"


# ─────────────────────────── USUÁRIOS ────────────────────────────────────────

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    perfil = Column(Enum(RolePerfil), nullable=False, default=RolePerfil.recepcao)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    aluno = relationship("Aluno", back_populates="usuario", uselist=False)
    professor = relationship("Professor", back_populates="usuario", uselist=False)
    logs = relationship("LogAuditoria", back_populates="usuario")


# ─────────────────────────── ALUNOS ──────────────────────────────────────────

class Aluno(Base):
    __tablename__ = "alunos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    nome = Column(String(150), nullable=False, index=True)
    cpf = Column(String(14), unique=True, index=True, nullable=False)
    telefone = Column(String(20))
    email = Column(String(200), index=True)
    data_nascimento = Column(Date)
    data_matricula_inicial = Column(Date)
    status = Column(Enum(StatusAluno), default=StatusAluno.ativo, nullable=False)
    papel_danca = Column(Enum(PapelDanca), default=PapelDanca.lider)
    nivel = Column(Enum(NivelAluno), default=NivelAluno.iniciante)
    foto_url = Column(String(500))
    observacoes = Column(Text)
    risco_evasao = Column(Enum(RiscoEvasao), default=RiscoEvasao.baixo)
    dance_score = Column(Integer, default=0)
    criado_em = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    usuario = relationship("Usuario", back_populates="aluno")
    matriculas = relationship("Matricula", foreign_keys="[Matricula.aluno_id]", back_populates="aluno")
    pagamentos = relationship("Pagamento", back_populates="aluno")
    frequencias = relationship("Frequencia", back_populates="aluno")
    evolucao = relationship("EvolucaoAluno", back_populates="aluno")
    parceiros_como_titular = relationship(
        "ParDanca", foreign_keys="ParDanca.aluno_a_id", back_populates="aluno_a"
    )
    parceiros_como_parceiro = relationship(
        "ParDanca", foreign_keys="ParDanca.aluno_b_id", back_populates="aluno_b"
    )
    notificacoes = relationship("Notificacao", back_populates="aluno")


# ─────────────────────────── PROFESSORES ─────────────────────────────────────

class Professor(Base):
    __tablename__ = "professores"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    nome = Column(String(150), nullable=False)
    email = Column(String(200))
    telefone = Column(String(20))
    especialidades = Column(String(500))  # JSON list of ModalidadeDanca
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    usuario = relationship("Usuario", back_populates="professor")
    turmas = relationship("Turma", back_populates="professor")


# ─────────────────────────── PLANOS ──────────────────────────────────────────

class Plano(Base):
    __tablename__ = "planos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(Text)
    aulas_por_semana = Column(Integer, default=1)
    duracao_dias = Column(Integer, default=30)
    valor = Column(Numeric(10, 2), nullable=False)
    e_casal = Column(Boolean, default=False)
    e_avulso = Column(Boolean, default=False)
    e_personal = Column(Boolean, default=False)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    matriculas = relationship("Matricula", back_populates="plano")


# ─────────────────────────── TURMAS ──────────────────────────────────────────

class Turma(Base):
    __tablename__ = "turmas"

    id = Column(Integer, primary_key=True, index=True)
    professor_id = Column(Integer, ForeignKey("professores.id"))
    modalidade = Column(Enum(ModalidadeDanca), nullable=False)
    nome = Column(String(150), nullable=False)
    dias_semana = Column(String(100))   # e.g. "segunda,quarta"
    horario_inicio = Column(String(10)) # "19:00"
    horario_fim = Column(String(10))    # "20:30"
    sala = Column(String(50))
    capacidade_maxima = Column(Integer, default=20)
    max_lideres = Column(Integer)
    max_seguidores = Column(Integer)
    nivel = Column(Enum(NivelAluno), default=NivelAluno.iniciante)
    ativa = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    professor = relationship("Professor", back_populates="turmas")
    matriculas = relationship("Matricula", back_populates="turma")
    aulas = relationship("Aula", back_populates="turma")
    lista_espera = relationship("ListaEspera", back_populates="turma")


# ─────────────────────────── MATRÍCULAS ──────────────────────────────────────

class Matricula(Base):
    __tablename__ = "matriculas"

    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    parceiro_id = Column(Integer, ForeignKey("alunos.id"), nullable=True)  # plano casal
    plano_id = Column(Integer, ForeignKey("planos.id"), nullable=False)
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=True)
    status = Column(Enum(StatusMatricula), default=StatusMatricula.ativa)
    data_inicio = Column(Date, nullable=False)
    data_fim = Column(Date, nullable=False)
    valor_negociado = Column(Numeric(10, 2))
    desconto_percentual = Column(Float, default=0.0)
    observacoes = Column(Text)
    criado_em = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    aluno = relationship("Aluno", foreign_keys=[aluno_id], back_populates="matriculas")
    parceiro = relationship("Aluno", foreign_keys=[parceiro_id])
    plano = relationship("Plano", back_populates="matriculas")
    turma = relationship("Turma", back_populates="matriculas")
    pagamentos = relationship("Pagamento", back_populates="matricula")
    historico = relationship("HistoricoMatricula", back_populates="matricula")


class HistoricoMatricula(Base):
    __tablename__ = "historico_matriculas"

    id = Column(Integer, primary_key=True)
    matricula_id = Column(Integer, ForeignKey("matriculas.id"), nullable=False)
    status_anterior = Column(Enum(StatusMatricula))
    status_novo = Column(Enum(StatusMatricula))
    observacao = Column(Text)
    alterado_por = Column(Integer, ForeignKey("usuarios.id"))
    criado_em = Column(DateTime, default=datetime.utcnow)

    matricula = relationship("Matricula", back_populates="historico")


# ─────────────────────────── FINANCEIRO ──────────────────────────────────────

class Pagamento(Base):
    __tablename__ = "pagamentos"

    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    matricula_id = Column(Integer, ForeignKey("matriculas.id"), nullable=True)
    valor = Column(Numeric(10, 2), nullable=False)
    desconto = Column(Numeric(10, 2), default=0)
    multa = Column(Numeric(10, 2), default=0)
    juros = Column(Numeric(10, 2), default=0)
    valor_total = Column(Numeric(10, 2), nullable=False)
    forma_pagamento = Column(Enum(FormaPagamento))
    status = Column(Enum(StatusPagamento), default=StatusPagamento.pendente)
    data_vencimento = Column(Date, nullable=False)
    data_pagamento = Column(Date)
    referencia_mes = Column(String(7))  # "2025-08"
    observacoes = Column(Text)
    criado_em = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    aluno = relationship("Aluno", back_populates="pagamentos")
    matricula = relationship("Matricula", back_populates="pagamentos")


# ─────────────────────────── AULAS / FREQUÊNCIA ──────────────────────────────

class Aula(Base):
    __tablename__ = "aulas"

    id = Column(Integer, primary_key=True, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=False)
    data = Column(Date, nullable=False)
    horario_inicio = Column(String(10))
    horario_fim = Column(String(10))
    observacoes = Column(Text)
    criado_em = Column(DateTime, default=datetime.utcnow)

    turma = relationship("Turma", back_populates="aulas")
    frequencias = relationship("Frequencia", back_populates="aula")
    pares_formados = relationship("ParAula", back_populates="aula")


class Frequencia(Base):
    __tablename__ = "frequencias"

    id = Column(Integer, primary_key=True)
    aula_id = Column(Integer, ForeignKey("aulas.id"), nullable=False)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    presente = Column(Boolean, default=False)
    justificativa = Column(String(300))
    criado_em = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("aula_id", "aluno_id"),)

    aula = relationship("Aula", back_populates="frequencias")
    aluno = relationship("Aluno", back_populates="frequencias")


# ─────────────────────────── DANCEMATCH / PARCEIROS ──────────────────────────

class ParDanca(Base):
    """Registra pares fixos ou eventuais entre alunos."""
    __tablename__ = "pares_danca"

    id = Column(Integer, primary_key=True)
    aluno_a_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    aluno_b_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    modalidade = Column(Enum(ModalidadeDanca))
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=True)
    e_fixo = Column(Boolean, default=False)
    compatibilidade_score = Column(Float, default=0.0)
    inicio = Column(Date)
    fim = Column(Date)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    aluno_a = relationship("Aluno", foreign_keys=[aluno_a_id], back_populates="parceiros_como_titular")
    aluno_b = relationship("Aluno", foreign_keys=[aluno_b_id], back_populates="parceiros_como_parceiro")


class ParAula(Base):
    """Pares formados pelo DanceMatch Engine para uma aula específica."""
    __tablename__ = "pares_aula"

    id = Column(Integer, primary_key=True)
    aula_id = Column(Integer, ForeignKey("aulas.id"), nullable=False)
    lider_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    seguidor_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    rodada = Column(Integer, default=1)
    compatibilidade_score = Column(Float)
    criado_em = Column(DateTime, default=datetime.utcnow)

    aula = relationship("Aula", back_populates="pares_formados")


class ListaEspera(Base):
    __tablename__ = "lista_espera"

    id = Column(Integer, primary_key=True)
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=False)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    papel_danca = Column(Enum(PapelDanca))
    posicao = Column(Integer, nullable=False)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    turma = relationship("Turma", back_populates="lista_espera")


# ─────────────────────────── EVOLUÇÃO ────────────────────────────────────────

class EvolucaoAluno(Base):
    __tablename__ = "evolucao_alunos"

    id = Column(Integer, primary_key=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    professor_id = Column(Integer, ForeignKey("professores.id"))
    modalidade = Column(Enum(ModalidadeDanca))
    nivel_anterior = Column(Enum(NivelAluno))
    nivel_novo = Column(Enum(NivelAluno))
    postura = Column(Integer)        # 1–10
    conducao = Column(Integer)       # 1–10
    musicalidade = Column(Integer)   # 1–10
    tecnica = Column(Integer)        # 1–10
    ritmo = Column(Integer)          # 1–10
    observacoes = Column(Text)
    avaliado_em = Column(Date, default=datetime.utcnow)
    criado_em = Column(DateTime, default=datetime.utcnow)

    aluno = relationship("Aluno", back_populates="evolucao")


# ─────────────────────────── NOTIFICAÇÕES ────────────────────────────────────

class Notificacao(Base):
    __tablename__ = "notificacoes"

    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    tipo = Column(String(50))   # vencimento, falta, evasao, boas_vindas, lista_espera
    canal = Column(String(30))  # email, whatsapp, push
    assunto = Column(String(300))
    mensagem = Column(Text)
    enviada = Column(Boolean, default=False)
    erro = Column(Text)
    criado_em = Column(DateTime, default=datetime.utcnow)
    enviada_em = Column(DateTime)

    aluno = relationship("Aluno", back_populates="notificacoes")


# ─────────────────────────── EVENTOS ─────────────────────────────────────────

class Evento(Base):
    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False)
    descricao = Column(Text)
    modalidade = Column(Enum(ModalidadeDanca))
    data_evento = Column(Date, nullable=False)
    horario = Column(String(10))
    local = Column(String(200))
    capacidade = Column(Integer)
    capacidade_lideres = Column(Integer)
    capacidade_seguidores = Column(Integer)
    valor = Column(Numeric(10, 2), default=0)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    inscricoes = relationship("InscricaoEvento", back_populates="evento")


class InscricaoEvento(Base):
    __tablename__ = "inscricoes_eventos"

    id = Column(Integer, primary_key=True)
    evento_id = Column(Integer, ForeignKey("eventos.id"), nullable=False)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), nullable=False)
    papel_danca = Column(Enum(PapelDanca))
    pago = Column(Boolean, default=False)
    criado_em = Column(DateTime, default=datetime.utcnow)

    evento = relationship("Evento", back_populates="inscricoes")


# ─────────────────────────── AUDITORIA ───────────────────────────────────────

class LogAuditoria(Base):
    __tablename__ = "logs_auditoria"

    id = Column(BigInteger, primary_key=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    acao = Column(String(100))   # CREATE_ALUNO, UPDATE_MATRICULA, etc.
    tabela = Column(String(100))
    registro_id = Column(Integer)
    detalhe = Column(Text)
    ip = Column(String(50))
    criado_em = Column(DateTime, default=datetime.utcnow)

    usuario = relationship("Usuario", back_populates="logs")
