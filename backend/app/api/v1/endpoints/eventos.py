from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Evento, InscricaoEvento, ModalidadeDanca, PapelDanca, Usuario

router = APIRouter()


class EventoCreate(BaseModel):
    nome: str
    descricao: Optional[str] = None
    modalidade: Optional[ModalidadeDanca] = None
    data_evento: date
    horario: Optional[str] = None
    local: Optional[str] = None
    capacidade: Optional[int] = None
    capacidade_lideres: Optional[int] = None
    capacidade_seguidores: Optional[int] = None
    valor: float = 0.0


@router.get("/")
def listar(db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    return db.query(Evento).filter(Evento.ativo == True).all()


@router.post("/", status_code=201)
def criar(data: EventoCreate, db: Session = Depends(get_db), _: Usuario = Depends(get_current_user)):
    evento = Evento(**data.model_dump())
    db.add(evento)
    db.commit()
    db.refresh(evento)
    return evento


@router.post("/{evento_id}/inscrever")
def inscrever(
    evento_id: int,
    aluno_id: int,
    papel: PapelDanca,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    evento = db.query(Evento).filter(Evento.id == evento_id).first()
    if not evento:
        raise HTTPException(404, "Evento não encontrado")
    inscricao = InscricaoEvento(evento_id=evento_id, aluno_id=aluno_id, papel_danca=papel)
    db.add(inscricao)
    db.commit()
    return {"detail": "Inscrição realizada"}


@router.get("/{evento_id}/balanco")
def balanco_evento(
    evento_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    inscritos = db.query(InscricaoEvento).filter(InscricaoEvento.evento_id == evento_id).all()
    lideres = sum(1 for i in inscritos if i.papel_danca == PapelDanca.lider)
    seguidores = sum(1 for i in inscritos if i.papel_danca == PapelDanca.seguidor)
    return {"total": len(inscritos), "lideres": lideres, "seguidores": seguidores}
