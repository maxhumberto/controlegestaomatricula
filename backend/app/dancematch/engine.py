"""
DanceMatch Engine — the core differentiator of DanceManager.

Responsibilities:
1. Balance check: lider/seguidor ratio per class
2. Pair formation: smart algorithm considering level, history, compatibility
3. Rotation: multi-round rotation avoiding repeated pairs
4. Compatibility score: multi-factor scoring between two dancers
5. Partner recommendation: suggest best available partners
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.models.models import (
    Aluno, Aula, FrequenciaAluno, NivelAluno, PapelDanca, ParAula, Turma
)


NIVEL_WEIGHT = {
    NivelAluno.iniciante: 1,
    NivelAluno.basico: 2,
    NivelAluno.intermediario: 3,
    NivelAluno.avancado: 4,
    NivelAluno.profissional: 5,
}


@dataclass
class DancerProfile:
    aluno_id: int
    nome: str
    papel: PapelDanca
    nivel: NivelAluno
    dance_score: int = 0
    aulas_juntos_historico: dict = field(default_factory=dict)  # {partner_id: count}


def _nivel_diff(a: DancerProfile, b: DancerProfile) -> float:
    """Return 0.0–1.0 compatibility based on level proximity."""
    diff = abs(NIVEL_WEIGHT[a.nivel] - NIVEL_WEIGHT[b.nivel])
    return max(0.0, 1.0 - diff * 0.25)


def _history_penalty(a: DancerProfile, b: DancerProfile) -> float:
    """
    Penalise pairs that danced together many times (encourages rotation).
    Returns 0.0–1.0 (1.0 = never danced together).
    """
    times = a.aulas_juntos_historico.get(b.aluno_id, 0)
    return max(0.0, 1.0 - times * 0.1)


def compatibility_score(a: DancerProfile, b: DancerProfile) -> float:
    """
    Composite compatibility score [0.0 – 1.0].
    Weights: level proximity (40%) + rotation freshness (60%)
    """
    nivel = _nivel_diff(a, b)
    history = _history_penalty(a, b)
    return round(nivel * 0.4 + history * 0.6, 4)


def form_pairs(
    lideres: List[DancerProfile],
    seguidores: List[DancerProfile],
    num_rounds: int = 1,
) -> List[List[Tuple[DancerProfile, DancerProfile]]]:
    """
    Generate `num_rounds` rounds of lider-seguidor pairs using a greedy
    best-score matching, then rotate by cycling seguidores.

    Returns list[round] where each round is list[(lider, seguidor)].
    """
    rounds: List[List[Tuple[DancerProfile, DancerProfile]]] = []
    min_pairs = min(len(lideres), len(seguidores))

    if min_pairs == 0:
        return rounds

    seg_pool = list(seguidores)

    for round_num in range(num_rounds):
        # Greedy matching: for each lider pick best available seguidor
        available = list(seg_pool)
        paired_lideres = list(lideres[:min_pairs])
        pairs: List[Tuple[DancerProfile, DancerProfile]] = []

        for lider in paired_lideres:
            if not available:
                break
            scores = [(compatibility_score(lider, s), s) for s in available]
            scores.sort(key=lambda x: -x[0])
            best_score, best_seg = scores[0]
            pairs.append((lider, best_seg))
            available.remove(best_seg)
            # update history
            lider.aulas_juntos_historico[best_seg.aluno_id] = (
                lider.aulas_juntos_historico.get(best_seg.aluno_id, 0) + 1
            )
            best_seg.aulas_juntos_historico[lider.aluno_id] = (
                best_seg.aulas_juntos_historico.get(lider.aluno_id, 0) + 1
            )

        rounds.append(pairs)
        # Rotate seguidores for next round
        seg_pool = seg_pool[1:] + seg_pool[:1]

    return rounds


def check_turma_balance(turma: Turma, db: Session) -> dict:
    """
    Returns balance info for a Turma: counts, ratio and recommendation.
    """
    from app.models.models import Matricula, StatusMatricula

    matriculas = (
        db.query(Matricula)
        .filter(
            Matricula.turma_id == turma.id,
            Matricula.status == StatusMatricula.ativa,
        )
        .all()
    )

    lideres = sum(
        1 for m in matriculas if m.aluno and m.aluno.papel_danca == PapelDanca.lider
    )
    seguidores = sum(
        1 for m in matriculas if m.aluno and m.aluno.papel_danca == PapelDanca.seguidor
    )
    ambos = sum(
        1 for m in matriculas if m.aluno and m.aluno.papel_danca == PapelDanca.ambos
    )
    total = len(matriculas)

    pct_lideres = round(lideres / total * 100, 1) if total else 0
    pct_seguidores = round(seguidores / total * 100, 1) if total else 0

    desequilibrio = abs(lideres - seguidores)
    status = "equilibrado"
    if desequilibrio >= 4:
        status = "critico"
    elif desequilibrio >= 2:
        status = "atencao"

    return {
        "turma_id": turma.id,
        "turma_nome": turma.nome,
        "total": total,
        "lideres": lideres,
        "seguidores": seguidores,
        "ambos": ambos,
        "pct_lideres": pct_lideres,
        "pct_seguidores": pct_seguidores,
        "desequilibrio": desequilibrio,
        "status_balanco": status,
    }


def recommend_partners(
    aluno: DancerProfile,
    candidatos: List[DancerProfile],
    top_n: int = 5,
) -> List[dict]:
    """Return top-N partner recommendations with score."""
    opposite_papel = PapelDanca.seguidor if aluno.papel == PapelDanca.lider else PapelDanca.lider
    filtered = [c for c in candidatos if c.papel in (opposite_papel, PapelDanca.ambos)]
    scored = [(compatibility_score(aluno, c), c) for c in filtered]
    scored.sort(key=lambda x: -x[0])
    return [
        {"aluno_id": c.aluno_id, "nome": c.nome, "nivel": c.nivel, "score": s}
        for s, c in scored[:top_n]
    ]
