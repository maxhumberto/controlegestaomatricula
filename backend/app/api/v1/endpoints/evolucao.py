from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import EvolucaoAluno, ModalidadeDanca, NivelAluno, Usuario

router = APIRouter()


class EvolucaoCreate(BaseModel):
    aluno_id: int
    professor_id: Optional[int] = None
    modalidade: ModalidadeDanca
    nivel_anterior: NivelAluno
    nivel_novo: NivelAluno
    postura: Optional[int] = None       # 1-10
    conducao: Optional[int] = None
    musicalidade: Optional[int] = None
    tecnica: Optional[int] = None
    ritmo: Optional[int] = None
    observacoes: Optional[str] = None
    avaliado_em: Optional[date] = None


@router.post("/", status_code=201)
def registrar_evolucao(
    data: EvolucaoCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    ev = EvolucaoAluno(**data.model_dump())
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev


@router.get("/aluno/{aluno_id}")
def historico_evolucao(
    aluno_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    return (
        db.query(EvolucaoAluno)
        .filter(EvolucaoAluno.aluno_id == aluno_id)
        .order_by(EvolucaoAluno.avaliado_em.desc())
        .all()
    )
