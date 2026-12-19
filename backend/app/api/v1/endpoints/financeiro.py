from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import Pagamento, FormaPagamento, StatusPagamento, Usuario

router = APIRouter()


class PagamentoCreate(BaseModel):
    aluno_id: int
    matricula_id: Optional[int] = None
    valor: float
    desconto: float = 0.0
    multa: float = 0.0
    juros: float = 0.0
    forma_pagamento: Optional[FormaPagamento] = None
    data_vencimento: date
    referencia_mes: Optional[str] = None  # "2025-08"
    observacoes: Optional[str] = None


class PagamentoOut(BaseModel):
    id: int
    aluno_id: int
    valor: float
    valor_total: float
    status: StatusPagamento
    data_vencimento: date
    data_pagamento: Optional[date]
    forma_pagamento: Optional[FormaPagamento]
    referencia_mes: Optional[str]

    class Config:
        from_attributes = True


@router.get("/", response_model=List[PagamentoOut])
def listar(
    aluno_id: Optional[int] = None,
    status: Optional[StatusPagamento] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = db.query(Pagamento)
    if aluno_id:
        q = q.filter(Pagamento.aluno_id == aluno_id)
    if status:
        q = q.filter(Pagamento.status == status)
    return q.order_by(Pagamento.data_vencimento.desc()).limit(200).all()


@router.post("/", response_model=PagamentoOut, status_code=201)
def registrar(
    data: PagamentoCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    total = data.valor - data.desconto + data.multa + data.juros
    pag = Pagamento(
        aluno_id=data.aluno_id,
        matricula_id=data.matricula_id,
        valor=data.valor,
        desconto=data.desconto,
        multa=data.multa,
        juros=data.juros,
        valor_total=total,
        forma_pagamento=data.forma_pagamento,
        data_vencimento=data.data_vencimento,
        referencia_mes=data.referencia_mes,
        observacoes=data.observacoes,
    )
    db.add(pag)
    db.commit()
    db.refresh(pag)
    return pag


@router.patch("/{pagamento_id}/confirmar")
def confirmar(
    pagamento_id: int,
    forma: FormaPagamento,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    pag = db.query(Pagamento).filter(Pagamento.id == pagamento_id).first()
    if not pag:
        raise HTTPException(404, "Pagamento não encontrado")
    pag.status = StatusPagamento.pago
    pag.data_pagamento = date.today()
    pag.forma_pagamento = forma
    db.commit()
    return {"detail": "Pagamento confirmado"}
