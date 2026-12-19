"""
DanceMatch Engine API — balance check, pair formation, recommendations.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Aluno, Aula, Matricula, Turma, StatusMatricula, Usuario
from app.dancematch.engine import (
    DancerProfile,
    check_turma_balance,
    form_pairs,
    recommend_partners,
)

router = APIRouter()


def _build_profile(aluno: Aluno) -> DancerProfile:
    return DancerProfile(
        aluno_id=aluno.id,
        nome=aluno.nome,
        papel=aluno.papel_danca,
        nivel=aluno.nivel,
        dance_score=aluno.dance_score or 0,
    )


@router.get("/balanco/{turma_id}")
def balanco(
    turma_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    turma = db.query(Turma).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(404, "Turma não encontrada")
    return check_turma_balance(turma, db)


@router.post("/formar-pares/{turma_id}")
def formar_pares(
    turma_id: int,
    num_rounds: int = 1,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    """Generate lider-seguidor pairs for a class."""
    turma = db.query(Turma).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(404, "Turma não encontrada")

    matriculas = (
        db.query(Matricula)
        .filter(
            Matricula.turma_id == turma_id,
            Matricula.status == StatusMatricula.ativa,
        )
        .all()
    )

    from app.models.models import PapelDanca
    lideres = [_build_profile(m.aluno) for m in matriculas if m.aluno and m.aluno.papel_danca == PapelDanca.lider]
    seguidores = [_build_profile(m.aluno) for m in matriculas if m.aluno and m.aluno.papel_danca == PapelDanca.seguidor]

    rounds = form_pairs(lideres, seguidores, num_rounds)

    result = []
    for i, round_pairs in enumerate(rounds, 1):
        result.append({
            "rodada": i,
            "pares": [
                {
                    "lider": {"id": l.aluno_id, "nome": l.nome, "nivel": l.nivel},
                    "seguidor": {"id": s.aluno_id, "nome": s.nome, "nivel": s.nivel},
                    "compatibilidade": round(
                        (abs(list(l.nivel.__class__).index(l.nivel) -
                             list(s.nivel.__class__).index(s.nivel)) == 0) * 1.0, 2
                    ),
                }
                for l, s in round_pairs
            ],
        })
    return result


@router.get("/recomendar-parceiros/{aluno_id}")
def recomendar_parceiros(
    aluno_id: int,
    turma_id: Optional[int] = None,
    top_n: int = 5,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(404, "Aluno não encontrado")

    if turma_id:
        # Directly query Matricula for aluno_ids in the turma
        matriculas_turma = (
            db.query(Matricula.aluno_id)
            .filter(
                Matricula.turma_id == turma_id,
                Matricula.status == StatusMatricula.ativa,
                Matricula.aluno_id != aluno_id,
            )
            .all()
        )
        candidato_ids = [row[0] for row in matriculas_turma]
        rows = db.query(Aluno).filter(Aluno.id.in_(candidato_ids)).all()
    else:
        rows = db.query(Aluno).filter(Aluno.id != aluno_id).all()

    candidatos = [_build_profile(a) for a in rows]
    profile = _build_profile(aluno)
    return recommend_partners(profile, candidatos, top_n)


@router.get("/balanco-geral")
def balanco_geral(
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    """Balance summary for all active classes."""
    turmas = db.query(Turma).filter(Turma.ativa == True).all()
    return [check_turma_balance(t, db) for t in turmas]
