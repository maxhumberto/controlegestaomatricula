from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import date

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Aluno, NivelAluno, PapelDanca, RiscoEvasao, StatusAluno, Usuario
from app.core.security import get_password_hash

router = APIRouter()


class AlunoCreate(BaseModel):
    nome: str
    cpf: str
    telefone: Optional[str] = None
    email: Optional[str] = None
    data_nascimento: Optional[date] = None
    papel_danca: PapelDanca = PapelDanca.lider
    nivel: NivelAluno = NivelAluno.iniciante
    observacoes: Optional[str] = None


class AlunoUpdate(BaseModel):
    nome: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    papel_danca: Optional[PapelDanca] = None
    nivel: Optional[NivelAluno] = None
    status: Optional[StatusAluno] = None
    observacoes: Optional[str] = None


class AlunoOut(BaseModel):
    id: int
    nome: str
    cpf: str
    email: Optional[str]
    telefone: Optional[str]
    status: StatusAluno
    papel_danca: PapelDanca
    nivel: NivelAluno
    risco_evasao: RiscoEvasao
    dance_score: int

    class Config:
        from_attributes = True


@router.get("/", response_model=List[AlunoOut])
def listar_alunos(
    status: Optional[StatusAluno] = None,
    risco: Optional[RiscoEvasao] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = db.query(Aluno)
    if status:
        q = q.filter(Aluno.status == status)
    if risco:
        q = q.filter(Aluno.risco_evasao == risco)
    return q.offset(skip).limit(limit).all()


@router.post("/", response_model=AlunoOut, status_code=201)
def criar_aluno(
    data: AlunoCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    if db.query(Aluno).filter(Aluno.cpf == data.cpf).first():
        raise HTTPException(400, detail="CPF já cadastrado")
    aluno = Aluno(**data.model_dump(), data_matricula_inicial=date.today())
    db.add(aluno)
    db.commit()
    db.refresh(aluno)
    return aluno


@router.get("/{aluno_id}", response_model=AlunoOut)
def obter_aluno(
    aluno_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(404, detail="Aluno não encontrado")
    return aluno


@router.patch("/{aluno_id}", response_model=AlunoOut)
def atualizar_aluno(
    aluno_id: int,
    data: AlunoUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(404, detail="Aluno não encontrado")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(aluno, field, value)
    db.commit()
    db.refresh(aluno)
    return aluno


@router.delete("/{aluno_id}", status_code=204)
def desativar_aluno(
    aluno_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(404, detail="Aluno não encontrado")
    aluno.status = StatusAluno.inativo
    db.commit()
