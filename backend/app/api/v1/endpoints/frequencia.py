from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Aula, Frequencia, Turma, Usuario

router = APIRouter()


class AulaCreate(BaseModel):
    turma_id: int
    data: date
    horario_inicio: Optional[str] = None
    horario_fim: Optional[str] = None
    observacoes: Optional[str] = None


class FrequenciaRegister(BaseModel):
    aula_id: int
    presencas: List[dict]  # [{"aluno_id": 1, "presente": true}]


@router.post("/aulas", status_code=201)
def criar_aula(
    data: AulaCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    turma = db.query(Turma).filter(Turma.id == data.turma_id).first()
    if not turma:
        raise HTTPException(404, "Turma não encontrada")
    aula = Aula(**data.model_dump())
    db.add(aula)
    db.commit()
    db.refresh(aula)
    return aula


@router.post("/registrar")
def registrar_frequencia(
    data: FrequenciaRegister,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    aula = db.query(Aula).filter(Aula.id == data.aula_id).first()
    if not aula:
        raise HTTPException(404, "Aula não encontrada")
    for item in data.presencas:
        freq = db.query(Frequencia).filter(
            Frequencia.aula_id == data.aula_id,
            Frequencia.aluno_id == item["aluno_id"],
        ).first()
        if freq:
            freq.presente = item["presente"]
        else:
            db.add(Frequencia(
                aula_id=data.aula_id,
                aluno_id=item["aluno_id"],
                presente=item["presente"],
            ))
    db.commit()
    return {"detail": "Frequência registrada"}


@router.get("/aluno/{aluno_id}")
def frequencia_aluno(
    aluno_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    registros = (
        db.query(Frequencia)
        .filter(Frequencia.aluno_id == aluno_id)
        .order_by(Frequencia.criado_em.desc())
        .all()
    )
    total = len(registros)
    presentes = sum(1 for r in registros if r.presente)
    return {
        "total_aulas": total,
        "presencas": presentes,
        "faltas": total - presentes,
        "percentual": round(presentes / total * 100, 1) if total else 0,
    }
