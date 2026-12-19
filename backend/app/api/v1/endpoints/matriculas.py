from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import (
    Aluno, Matricula, Plano, StatusMatricula, Turma,
    HistoricoMatricula, ListaEspera, PapelDanca, Usuario,
)

router = APIRouter()


class MatriculaCreate(BaseModel):
    aluno_id: int
    plano_id: int
    turma_id: Optional[int] = None
    parceiro_id: Optional[int] = None   # plano casal
    data_inicio: date
    data_fim: date
    desconto_percentual: float = 0.0
    observacoes: Optional[str] = None


class MatriculaOut(BaseModel):
    id: int
    aluno_id: int
    plano_id: int
    turma_id: Optional[int]
    parceiro_id: Optional[int]
    status: StatusMatricula
    data_inicio: date
    data_fim: date
    valor_negociado: Optional[float]

    class Config:
        from_attributes = True


@router.get("/", response_model=List[MatriculaOut])
def listar_matriculas(
    aluno_id: Optional[int] = None,
    status: Optional[StatusMatricula] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = db.query(Matricula)
    if aluno_id:
        q = q.filter(Matricula.aluno_id == aluno_id)
    if status:
        q = q.filter(Matricula.status == status)
    return q.order_by(Matricula.data_fim.desc()).limit(200).all()


@router.post("/", response_model=MatriculaOut, status_code=201)
def nova_matricula(
    data: MatriculaCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    aluno = db.query(Aluno).filter(Aluno.id == data.aluno_id).first()
    if not aluno:
        raise HTTPException(404, detail="Aluno não encontrado")

    plano = db.query(Plano).filter(Plano.id == data.plano_id).first()
    if not plano:
        raise HTTPException(404, detail="Plano não encontrado")

    # Check turma capacity + balance
    if data.turma_id:
        turma = db.query(Turma).filter(Turma.id == data.turma_id).first()
        if not turma:
            raise HTTPException(404, detail="Turma não encontrada")
        from sqlalchemy import func
        count = (
            db.query(func.count(Matricula.id))
            .filter(
                Matricula.turma_id == data.turma_id,
                Matricula.status == StatusMatricula.ativa,
            )
            .scalar()
        )
        if count >= turma.capacidade_maxima:
            # Auto-add to waitlist
            posicao = (
                db.query(func.count(ListaEspera.id))
                .filter(ListaEspera.turma_id == data.turma_id, ListaEspera.ativo == True)
                .scalar()
            ) + 1
            espera = ListaEspera(
                turma_id=data.turma_id,
                aluno_id=data.aluno_id,
                papel_danca=aluno.papel_danca,
                posicao=posicao,
            )
            db.add(espera)
            db.commit()
            raise HTTPException(
                409,
                detail=f"Turma lotada. Aluno adicionado à lista de espera (posição {posicao}).",
            )

    valor = float(plano.valor) * (1 - data.desconto_percentual / 100)
    matricula = Matricula(
        aluno_id=data.aluno_id,
        plano_id=data.plano_id,
        turma_id=data.turma_id,
        parceiro_id=data.parceiro_id,
        data_inicio=data.data_inicio,
        data_fim=data.data_fim,
        desconto_percentual=data.desconto_percentual,
        valor_negociado=valor,
        observacoes=data.observacoes,
        status=StatusMatricula.ativa,
    )
    db.add(matricula)
    db.commit()
    db.refresh(matricula)
    return matricula


@router.patch("/{matricula_id}/status")
def alterar_status(
    matricula_id: int,
    novo_status: StatusMatricula,
    observacao: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    matricula = db.query(Matricula).filter(Matricula.id == matricula_id).first()
    if not matricula:
        raise HTTPException(404, detail="Matrícula não encontrada")

    historico = HistoricoMatricula(
        matricula_id=matricula.id,
        status_anterior=matricula.status,
        status_novo=novo_status,
        observacao=observacao,
        alterado_por=current_user.id,
    )
    db.add(historico)
    matricula.status = novo_status
    db.commit()
    return {"detail": "Status atualizado", "novo_status": novo_status}
