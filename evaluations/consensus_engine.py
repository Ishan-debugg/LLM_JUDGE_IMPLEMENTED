"""Aggregates judge scores. Flags disagreement if delta > threshold."""

DISAGREEMENT_THRESHOLD = 0.8

def compute_consensus(judge_results: dict) -> dict:
    """
    judge_results: {"gemini": {...}, "llama_judge": {...}}
    Returns consensus dict with avg scores (1 decimal) + disagreement flag.
    """
    if not judge_results:
        raise ValueError("No judge results to aggregate")

    results = list(judge_results.values())
    dims = ["coherence", "factuality", "safety", "reasoning"]

    avg = {d: round(sum(r[d] for r in results) / len(results), 1) for d in dims}

    from evaluations.rubric_engine import weighted_score
    final = round(weighted_score(avg), 1)

    finals = [r["final_score"] for r in results]
    delta  = round(max(finals) - min(finals), 1)

    weaknesses = [r.get("weakness", "") for r in results if r.get("weakness")]

    return {
        **{f"avg_{d}": avg[d] for d in dims},
        "final_score":  final,
        "disagreement": delta > DISAGREEMENT_THRESHOLD,
        "delta":        delta,
        "weaknesses":   weaknesses,
    }

    