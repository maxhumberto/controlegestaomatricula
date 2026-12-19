from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Notificacao, Usuario

router = APIRouter()


@router.get("/aluno/{aluno_id}")
def listar_notificacoes(
    aluno_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    return (
        db.query(Notificacao)
        .filter(Notificacao.aluno_id == aluno_id)
        .order_by(Notificacao.criado_em.desc())
        .limit(50)
        .all()
    )


@router.post("/disparar-vencimentos")
def disparar_vencimentos(
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    from app.services.notificacao_service import job_notificacoes_vencimento
    n = job_notificacoes_vencimento(db)
    return {"notificacoes_enviadas": n}
