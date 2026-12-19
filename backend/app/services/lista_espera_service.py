"""
Waitlist service — when a spot opens, notify and promote the first
person in the waitlist (preserving lider/seguidor balance).
"""
from sqlalchemy.orm import Session

from app.models.models import ListaEspera, Notificacao, Turma
from app.services.notificacao_service import send_email


def processar_lista_espera(db: Session) -> int:
    """
    For every active class that has available spots, promote the first
    person from the waitlist and notify them.
    Returns the number of promotions made.
    """
    from app.models.models import Matricula, StatusMatricula
    from sqlalchemy import func

    promoted = 0
    turmas = db.query(Turma).filter(Turma.ativa == True).all()

    for turma in turmas:
        total_matriculados = (
            db.query(func.count(Matricula.id))
            .filter(
                Matricula.turma_id == turma.id,
                Matricula.status == StatusMatricula.ativa,
            )
            .scalar()
            or 0
        )

        vagas = turma.capacidade_maxima - total_matriculados
        if vagas <= 0:
            continue

        # Pick the top person from waitlist
        proximo = (
            db.query(ListaEspera)
            .filter(
                ListaEspera.turma_id == turma.id,
                ListaEspera.ativo == True,
            )
            .order_by(ListaEspera.posicao)
            .first()
        )

        if not proximo:
            continue

        # Notify the student
        aluno = proximo.aluno if hasattr(proximo, "aluno") else None
        if aluno and aluno.email:
            subject = f"🎉 Vaga disponível — {turma.nome}!"
            body = f"""
            <p>Olá, <strong>{aluno.nome}</strong>! 🎉</p>
            <p>Uma vaga abriu na turma <strong>{turma.nome}</strong>.</p>
            <p>Acesse o sistema para confirmar sua matrícula.</p>
            """
            ok = send_email(aluno.email, subject, body)
            notif = Notificacao(
                aluno_id=aluno.id,
                tipo="lista_espera",
                canal="email",
                assunto=subject,
                mensagem=body,
                enviada=ok,
            )
            db.add(notif)

        proximo.ativo = False
        promoted += 1

    db.commit()
    return promoted
