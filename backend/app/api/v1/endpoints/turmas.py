from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Turma, ModalidadeDanca, NivelAluno, Professor, Usuario

router = APIRouter()


class TurmaCreate(BaseModel):
    nome: str
    modalidade: ModalidadeDanca
    professor_id: int
    dias_semana: str
    horario_inicio: str
    horario_fim: str
    sala: str = ""
    capacidade_maxima: int = 20
    max_lideres: int = None
    max_seguidores: int = None
    nivel: NivelAluno = NivelAluno.iniciante


class TurmaOut(BaseModel):
    id: int
    nome: str
    modalidade: ModalidadeDanca
    professor_id: int
    dias_semana: str
    horario_inicio: str
    horario_fim: str
    sala: str
    capacidade_maxima: int
    nivel: NivelAluno
    ativa: bool

    class Config:
        from_attributes = True


@router.get("/", response_model=List[TurmaOut])
def listar_turmas(db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    return db.query(Turma).filter(Turma.ativa == True).all()


@router.post("/", response_model=TurmaOut, status_code=201)
def criar_turma(
    data: TurmaCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    if not db.query(Professor).filter(Professor.id == data.professor_id).first():
        raise HTTPException(404, detail="Professor não encontrado")
    turma = Turma(**data.model_dump())
    db.add(turma)
    db.commit()
    db.refresh(turma)
    return turma


@router.get("/{turma_id}/balanco")
def balanco_turma(
    turma_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    turma = db.query(Turma).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(404, detail="Turma não encontrada")
    from app.dancematch.engine import check_turma_balance
    return check_turma_balance(turma, db)
