from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.ai.evasion import indicadores_escola, atualizar_risco_todos
from app.models.models import Usuario

router = APIRouter()


@router.get("/")
def dashboard(
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    return indicadores_escola(db)


@router.post("/atualizar-risco")
def atualizar_risco(
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    count = atualizar_risco_todos(db)
    return {"alunos_atualizados": count}
