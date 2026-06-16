"""Compare human feedback scores to AI consensus scores.

The helper keeps the dashboard-facing API stable while making the comparison
more robust to noisy rows and more informative about coverage.
"""

from collections import Counter
from math import floor, isfinite


def compute_alignment(human_rows: list[dict], consensus_rows: list[dict],
                      tolerance: float = 1.5) -> dict:
    """
    human_rows / consensus_rows both have keys: instruction_id, model, final_score
    tolerance: max score difference that still counts as agreement
    """
    if tolerance < 0:
        return {"error": "tolerance must be non-negative"}

    consensus_map, consensus_skipped = _prepare_rows(consensus_rows)

    pairs = []
    agreements = 0
    human_used = 0
    human_skipped = 0
    matched_keys = set()
    for row in human_rows:
        human_score = _score_or_none(row)
        if human_score is None:
            human_skipped += 1
            continue

        key = (row.get("instruction_id"), row.get("model"))
        if None in key:
            human_skipped += 1
            continue

        ai_score = consensus_map.get(key)
        if ai_score is None:
            continue

        human_used += 1
        matched_keys.add(key)
        delta = abs(human_score - ai_score)
        agreed = delta <= tolerance
        if agreed:
            agreements += 1
        pairs.append({
            "instruction_id": key[0],
            "model": key[1],
            "human": human_score,
            "ai": ai_score,
            "delta": round(delta, 2),
            "agreed": agreed,
            "annotator": row.get("annotator"),
        })

    if not pairs:
        return {
            "error": "No matching pairs found",
            "human_rows_seen": len(human_rows),
            "consensus_rows_seen": len(consensus_rows),
            "human_rows_skipped": human_skipped,
            "consensus_rows_skipped": consensus_skipped,
        }

    n = len(pairs)
    human_scores = [p["human"] for p in pairs]
    ai_scores = [p["ai"] for p in pairs]
    kappa = _kappa(human_scores, ai_scores)

    return {
        "total_pairs": n,
        "agreements": agreements,
        "agreement_pct": round(agreements / n * 100, 1),
        "avg_delta": round(sum(p["delta"] for p in pairs) / n, 3),
        "cohens_kappa": kappa,
        "interpretation": _label(kappa),
        "pairs": pairs,
        "human_rows_seen": len(human_rows),
        "consensus_rows_seen": len(consensus_rows),
        "human_rows_skipped": human_skipped,
        "consensus_rows_skipped": consensus_skipped,
        "human_rows_matched": human_used,
        "consensus_rows_matched": len(matched_keys),
    }


def _prepare_rows(rows: list[dict]) -> tuple[dict[tuple, float], int]:
    prepared = {}
    skipped = 0
    for row in rows:
        key = (row.get("instruction_id"), row.get("model"))
        score = _score_or_none(row)
        if None in key or score is None:
            skipped += 1
            continue
        prepared[key] = score
    return prepared, skipped


def _score_or_none(row: dict) -> float | None:
    score = row.get("final_score")
    try:
        score = float(score)
    except (TypeError, ValueError):
        return None
    return score if isfinite(score) else None


def _band(score, bands=10):
    score = max(1.0, min(10.0, float(score)))
    return min(max(int(floor(score + 0.5)) - 1, 0), bands - 1)


def _kappa(a_scores, b_scores, bands=10):
    n = len(a_scores)
    if n == 0:
        return 0.0

    a = [_band(s, bands) for s in a_scores]
    b = [_band(s, bands) for s in b_scores]
    observed = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    cats = set(ca) | set(cb)
    expected = sum((ca.get(c, 0) / n) * (cb.get(c, 0) / n) for c in cats)
    return round((observed - expected) / (1 - expected) if expected < 1 else 1.0, 4)


def _label(k):
    if k < 0:
        return "Poor"
    if k < 0.20:
        return "Slight"
    if k < 0.40:
        return "Fair"
    if k < 0.60:
        return "Moderate"
    if k < 0.80:
        return "Substantial"
    return "Almost Perfect"
