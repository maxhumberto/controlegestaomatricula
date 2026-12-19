from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Plano, Usuario

router = APIRouter()


class PlanoCreate(BaseModel):
    nome: str
    descricao: Optional[str] = None
    aulas_por_semana: int = 1
    duracao_dias: int = 30
    valor: float
    e_casal: bool = False
    e_avulso: bool = False
    e_personal: bool = False


class PlanoOut(BaseModel):
    id: int
    nome: str
    aulas_por_semana: int
    duracao_dias: int
    valor: float
    e_casal: bool
    e_avulso: bool
    e_personal: bool
    ativo: bool

    class Config:
        from_attributes = True


@router.get("/", response_model=List[PlanoOut])
def listar(db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    return db.query(Plano).filter(Plano.ativo == True).all()


@router.post("/", response_model=PlanoOut, status_code=201)
def criar(data: PlanoCreate, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    plano = Plano(**data.model_dump())
    db.add(plano)
    db.commit()
    db.refresh(plano)
    return plano


@router.delete("/{plano_id}", status_code=204)
def desativar(plano_id: int, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    plano = db.query(Plano).filter(Plano.id == plano_id).first()
    if not plano:
        raise HTTPException(404, "Plano não encontrado")
    plano.ativo = False
    db.commit()
