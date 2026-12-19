from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    alunos,
    matriculas,
    planos,
    turmas,
    financeiro,
    frequencia,
    dancematch,
    evolucao,
    eventos,
    dashboard,
    notificacoes,
)

router = APIRouter()

router.include_router(auth.router,         prefix="/auth",         tags=["Auth"])
router.include_router(alunos.router,       prefix="/alunos",       tags=["Alunos"])
router.include_router(matriculas.router,   prefix="/matriculas",   tags=["Matrículas"])
router.include_router(planos.router,       prefix="/planos",       tags=["Planos"])
router.include_router(turmas.router,       prefix="/turmas",       tags=["Turmas"])
router.include_router(financeiro.router,   prefix="/financeiro",   tags=["Financeiro"])
router.include_router(frequencia.router,   prefix="/frequencia",   tags=["Frequência"])
router.include_router(dancematch.router,   prefix="/dancematch",   tags=["DanceMatch Engine"])
router.include_router(evolucao.router,     prefix="/evolucao",     tags=["Evolução"])
router.include_router(eventos.router,      prefix="/eventos",      tags=["Eventos"])
router.include_router(dashboard.router,    prefix="/dashboard",    tags=["Dashboard"])
router.include_router(notificacoes.router, prefix="/notificacoes", tags=["Notificações"])
