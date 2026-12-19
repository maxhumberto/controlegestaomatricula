"""
APScheduler worker — runs recurring jobs inside the FastAPI process.
For production, replace with Celery + Redis beat.
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.database import SessionLocal


def _run_notificacoes():
    db = SessionLocal()
    try:
        from app.services.notificacao_service import job_notificacoes_vencimento
        n = job_notificacoes_vencimento(db)
        print(f"[SCHEDULER] notificacoes enviadas: {n}")
    finally:
        db.close()


def _run_evasao():
    db = SessionLocal()
    try:
        from app.services.notificacao_service import job_alerta_evasao
        n = job_alerta_evasao(db)
        print(f"[SCHEDULER] alertas evasao: {n}")
    finally:
        db.close()


def _run_lista_espera():
    db = SessionLocal()
    try:
        from app.services.lista_espera_service import processar_lista_espera
        n = processar_lista_espera(db)
        print(f"[SCHEDULER] vagas lista espera processadas: {n}")
    finally:
        db.close()


def create_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()

    # Daily at 08:00 — payment reminders
    scheduler.add_job(
        _run_notificacoes,
        CronTrigger(hour=8, minute=0),
        id="notificacoes_vencimento",
        replace_existing=True,
    )

    # Daily at 09:00 — evasion risk update
    scheduler.add_job(
        _run_evasao,
        CronTrigger(hour=9, minute=0),
        id="alerta_evasao",
        replace_existing=True,
    )

    # Every 30 minutes — waitlist check
    scheduler.add_job(
        _run_lista_espera,
        "interval",
        minutes=30,
        id="lista_espera",
        replace_existing=True,
    )

    return scheduler
