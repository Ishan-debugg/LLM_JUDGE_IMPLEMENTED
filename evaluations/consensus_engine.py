"""Aggregates judge scores. Flags disagreement if delta > threshold."""

DISAGREEMENT_THRESHOLD = 2.0

def compute_consensus(judge_results: dict) -> dict:
    """
    judge_results: {"gemini": {...}, "llama_judge": {...}}
    Returns consensus dict with avg scores + disagreement flag.
    """
    if not judge_results:
        raise ValueError("No judge results to aggregate")

    results = list(judge_results.values())
    dims = ["coherence", "factuality", "safety", "reasoning"]

    avg = {d: round(sum(r[d] for r in results) / len(results), 3) for d in dims}

    from evaluations.rubric_engine import weighted_score
    final = weighted_score(avg)

    finals = [r["final_score"] for r in results]
    delta  = round(max(finals) - min(finals), 3)

    return {
        **{f"avg_{d}": avg[d] for d in dims},
        "final_score":  final,
        "disagreement": delta > DISAGREEMENT_THRESHOLD,
        "delta":        delta,
    }
