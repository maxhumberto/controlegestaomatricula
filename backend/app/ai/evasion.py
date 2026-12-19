"""
AI / Data Engine — Evasion risk prediction and analytics.

V1: rule-based scoring (no ML dependency)
V2: scikit-learn logistic regression trained on historical data
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

import numpy as np
from sqlalchemy.orm import Session

from app.models.models import Aluno, Frequencia, Pagamento, RiscoEvasao, StatusPagamento


# ─── Rule-based scoring ──────────────────────────────────────────────────────

def _dias_sem_comparecer(aluno_id: int, db: Session) -> int:
    """Days since the aluno last attended a class."""
    last = (
        db.query(Frequencia)
        .filter(Frequencia.aluno_id == aluno_id, Frequencia.presente == True)
        .order_by(Frequencia.criado_em.desc())
        .first()
    )
    if not last:
        return 999
    delta = date.today() - last.criado_em.date()
    return delta.days


def _percentual_frequencia(aluno_id: int, db: Session, ultimas_n: int = 10) -> float:
    """Attendance rate over the last N classes."""
    registros = (
        db.query(Frequencia)
        .filter(Frequencia.aluno_id == aluno_id)
        .order_by(Frequencia.criado_em.desc())
        .limit(ultimas_n)
        .all()
    )
    if not registros:
        return 1.0
    return sum(1 for r in registros if r.presente) / len(registros)


def _tem_pagamento_atrasado(aluno_id: int, db: Session) -> bool:
    return (
        db.query(Pagamento)
        .filter(
            Pagamento.aluno_id == aluno_id,
            Pagamento.status == StatusPagamento.atrasado,
        )
        .first()
        is not None
    )


def calcular_risco_evasao(aluno: Aluno, db: Session) -> RiscoEvasao:
    """
    Rule-based evasion risk. Scoring [0–100]:
    - days without attending  (40%)
    - attendance rate         (40%)
    - overdue payment         (20%)
    """
    dias = _dias_sem_comparecer(aluno.id, db)
    freq = _percentual_frequencia(aluno.id, db)
    atrasado = _tem_pagamento_atrasado(aluno.id, db)

    score = 0

    # days without attending
    if dias >= 30:
        score += 40
    elif dias >= 14:
        score += 25
    elif dias >= 7:
        score += 10

    # attendance rate
    if freq < 0.4:
        score += 40
    elif freq < 0.65:
        score += 25
    elif freq < 0.80:
        score += 10

    # overdue payment
    if atrasado:
        score += 20

    if score >= 55:
        return RiscoEvasao.alto
    elif score >= 25:
        return RiscoEvasao.medio
    return RiscoEvasao.baixo


def atualizar_risco_todos(db: Session) -> int:
    """
    Recalculate evasion risk for all active students.
    Called by the nightly scheduler job.
    Returns the count of students updated.
    """
    from app.models.models import StatusAluno

    alunos = db.query(Aluno).filter(Aluno.status == StatusAluno.ativo).all()
    count = 0
    for aluno in alunos:
        novo_risco = calcular_risco_evasao(aluno, db)
        if aluno.risco_evasao != novo_risco:
            aluno.risco_evasao = novo_risco
            count += 1
    db.commit()
    return count


# ─── Analytics helpers ───────────────────────────────────────────────────────

def indicadores_escola(db: Session) -> dict:
    """
    Aggregate KPIs for the admin dashboard.
    Uses raw SQLAlchemy queries + Python computation.
    """
    from sqlalchemy import func, extract
    from app.models.models import (
        Matricula, Pagamento, StatusMatricula, StatusPagamento
    )

    hoje = date.today()
    inicio_mes = hoje.replace(day=1)

    total_alunos = db.query(func.count(Aluno.id)).scalar() or 0
    ativos = (
        db.query(func.count(Aluno.id))
        .filter(Aluno.status == "ativo")
        .scalar() or 0
    )

    vencendo_7 = (
        db.query(func.count(Matricula.id))
        .filter(
            Matricula.status == StatusMatricula.ativa,
            Matricula.data_fim >= hoje,
            Matricula.data_fim <= hoje + timedelta(days=7),
        )
        .scalar() or 0
    )

    atrasados = (
        db.query(func.count(Pagamento.id))
        .filter(Pagamento.status == StatusPagamento.atrasado)
        .scalar() or 0
    )

    receita_mes = (
        db.query(func.coalesce(func.sum(Pagamento.valor_total), 0))
        .filter(
            Pagamento.status == StatusPagamento.pago,
            Pagamento.data_pagamento >= inicio_mes,
        )
        .scalar() or 0
    )

    novos_mes = (
        db.query(func.count(Matricula.id))
        .filter(Matricula.data_inicio >= inicio_mes)
        .scalar() or 0
    )

    cancelamentos_mes = (
        db.query(func.count(Matricula.id))
        .filter(
            Matricula.status == StatusMatricula.cancelada,
            Matricula.atualizado_em >= inicio_mes,
        )
        .scalar() or 0
    )

    risco_alto = (
        db.query(func.count(Aluno.id))
        .filter(Aluno.risco_evasao == RiscoEvasao.alto)
        .scalar() or 0
    )

    return {
        "total_alunos": total_alunos,
        "ativos": ativos,
        "vencendo_7_dias": vencendo_7,
        "pagamentos_atrasados": atrasados,
        "receita_mes": float(receita_mes),
        "novos_mes": novos_mes,
        "cancelamentos_mes": cancelamentos_mes,
        "risco_evasao_alto": risco_alto,
    }
