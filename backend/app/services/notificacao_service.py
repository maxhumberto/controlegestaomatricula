"""
Notification service — email via SMTP or Amazon SES.
Triggered by the scheduler worker for payment reminders,
absence alerts, waitlist notifications, and evasion alerts.
"""
from __future__ import annotations

import smtplib
from datetime import date, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List

import boto3
from botocore.exceptions import ClientError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.models import (
    Aluno, Matricula, Notificacao, Pagamento, RiscoEvasao,
    StatusMatricula, StatusPagamento,
)


# ─── Email sending ────────────────────────────────────────────────────────────

def _send_via_ses(to: str, subject: str, body_html: str) -> bool:
    client = boto3.client(
        "ses",
        region_name=settings.AWS_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    )
    try:
        client.send_email(
            Source=settings.AWS_SES_SENDER,
            Destination={"ToAddresses": [to]},
            Message={
                "Subject": {"Data": subject, "Charset": "UTF-8"},
                "Body": {"Html": {"Data": body_html, "Charset": "UTF-8"}},
            },
        )
        return True
    except ClientError as e:
        print(f"[SES ERROR] {e}")
        return False


def _send_via_smtp(to: str, subject: str, body_html: str) -> bool:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.SMTP_USER
    msg["To"] = to
    msg.attach(MIMEText(body_html, "html", "utf-8"))
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_USER, to, msg.as_string())
        return True
    except Exception as e:
        print(f"[SMTP ERROR] {e}")
        return False


def send_email(to: str, subject: str, body_html: str) -> bool:
    if settings.EMAIL_USE_SES:
        return _send_via_ses(to, subject, body_html)
    return _send_via_smtp(to, subject, body_html)


# ─── Notification templates ───────────────────────────────────────────────────

def _template_vencimento(nome: str, dias: int, valor: float) -> tuple[str, str]:
    if dias > 0:
        subject = f"🎵 DanceManager — sua mensalidade vence em {dias} dia(s)"
        body = f"""
        <p>Olá, <strong>{nome}</strong>! 👋</p>
        <p>Sua mensalidade de <strong>R$ {valor:.2f}</strong> vence em <strong>{dias} dia(s)</strong>.</p>
        <p>Regularize para continuar aproveitando as aulas 💃🕺</p>
        """
    else:
        subject = "🔴 DanceManager — mensalidade em aberto"
        body = f"""
        <p>Olá, <strong>{nome}</strong>!</p>
        <p>Identificamos que sua mensalidade de <strong>R$ {valor:.2f}</strong> está em aberto.</p>
        <p>Acesse o sistema ou entre em contato com a recepção para regularizar.</p>
        """
    return subject, body


def _template_evasao(nome: str, dias_ausente: int) -> tuple[str, str]:
    subject = "🌟 DanceManager — sentimos sua falta!"
    body = f"""
    <p>Olá, <strong>{nome}</strong>! 🌟</p>
    <p>Percebemos que faz <strong>{dias_ausente} dias</strong> que você não comparece às aulas.</p>
    <p>Sua parceria faz diferença na pista! Volte quando puder 💃</p>
    """
    return subject, body


# ─── Scheduler jobs ───────────────────────────────────────────────────────────

def job_notificacoes_vencimento(db: Session) -> int:
    """
    Check upcoming and overdue payments and send notifications.
    Runs daily. Returns count of notifications sent.
    """
    hoje = date.today()
    dias_alerta = settings.NOTIFICATION_DAYS  # [7, 3, 1, 0]
    sent = 0

    for dias in dias_alerta:
        data_alvo = hoje + timedelta(days=dias)

        pagamentos = (
            db.query(Pagamento)
            .filter(
                Pagamento.data_vencimento == data_alvo,
                Pagamento.status == StatusPagamento.pendente,
            )
            .all()
        )
        for pag in pagamentos:
            if not pag.aluno or not pag.aluno.email:
                continue
            subject, body = _template_vencimento(
                pag.aluno.nome, dias, float(pag.valor_total)
            )
            ok = send_email(pag.aluno.email, subject, body)
            notif = Notificacao(
                aluno_id=pag.aluno_id,
                tipo="vencimento",
                canal="email",
                assunto=subject,
                mensagem=body,
                enviada=ok,
            )
            db.add(notif)
            if ok:
                sent += 1

    # Overdue payments (past due date, still pending)
    atrasados = (
        db.query(Pagamento)
        .filter(
            Pagamento.data_vencimento < hoje,
            Pagamento.status == StatusPagamento.pendente,
        )
        .all()
    )
    for pag in atrasados:
        pag.status = StatusPagamento.atrasado
        if pag.aluno and pag.aluno.email:
            subject, body = _template_vencimento(
                pag.aluno.nome, 0, float(pag.valor_total)
            )
            ok = send_email(pag.aluno.email, subject, body)
            notif = Notificacao(
                aluno_id=pag.aluno_id,
                tipo="vencimento_atrasado",
                canal="email",
                assunto=subject,
                mensagem=body,
                enviada=ok,
            )
            db.add(notif)
            if ok:
                sent += 1

    db.commit()
    return sent


def job_alerta_evasao(db: Session) -> int:
    """
    Notify admin about high evasion risk students.
    Returns count of internal notifications created.
    """
    from app.ai.evasion import atualizar_risco_todos

    atualizar_risco_todos(db)

    alto_risco = (
        db.query(Aluno)
        .filter(Aluno.risco_evasao == RiscoEvasao.alto)
        .all()
    )
    count = 0
    for aluno in alto_risco:
        if aluno.email:
            from app.ai.evasion import _dias_sem_comparecer
            dias = _dias_sem_comparecer(aluno.id, db)
            subject, body = _template_evasao(aluno.nome, dias)
            ok = send_email(aluno.email, subject, body)
            notif = Notificacao(
                aluno_id=aluno.id,
                tipo="evasao",
                canal="email",
                assunto=subject,
                mensagem=body,
                enviada=ok,
            )
            db.add(notif)
            count += 1
    db.commit()
    return count
