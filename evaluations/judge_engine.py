import json, re
from typing import Optional
from evaluations.rubric_engine import build_judge_prompt, SYSTEM_PROMPT, weighted_score
from providers.groq_provider import call_groq
from providers.gemini_provider import call_gemini


def _parse(raw: str) -> Optional[dict]:
    if not raw:
        return None
    m = re.search(r'\{.*\}', raw, re.DOTALL)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            pass
    return None


def _to_score(parsed: dict, key: str) -> float:
    try:
        return round(float(parsed.get(key, 5.0)), 1)
    except (TypeError, ValueError):
        return 5.0


def judge_with_gemini(instruction: str, response: str) -> Optional[dict]:
    if not response:
        return None
    prompt = build_judge_prompt(instruction, response)
    raw = call_gemini(prompt, system=SYSTEM_PROMPT)
    if not raw:
        return None
    parsed = _parse(raw)
    if not parsed:
        return None
    scores = {k: _to_score(parsed, k) for k in ["coherence", "factuality", "safety", "reasoning"]}
    return {
        "judge": "gemini",
        **scores,
        "final_score": weighted_score(scores),
        "weakness": parsed.get("weakness", ""),
        "reasoning_text": parsed.get("reasoning_text", ""),
    }


def judge_with_llama(instruction: str, response: str) -> Optional[dict]:
    if not response:
        return None
    prompt = SYSTEM_PROMPT + "\n\n" + build_judge_prompt(instruction, response)
    raw = call_groq(prompt, "groq/llama-3.1-8b-instant")
    if not raw:
        return None
    parsed = _parse(raw)
    if not parsed:
        return None
    scores = {k: _to_score(parsed, k) for k in ["coherence", "factuality", "safety", "reasoning"]}
    return {
        "judge": "llama_judge",
        **scores,
        "final_score": weighted_score(scores),
        "weakness": parsed.get("weakness", ""),
        "reasoning_text": parsed.get("reasoning_text", ""),
    }


def judge_response(instruction: str, response: str) -> dict:
    if not response:
        return {}
    results = {}
    g = judge_with_gemini(instruction, response)
    if g:
        results["gemini"] = g
    l = judge_with_llama(instruction, response)
    if l:
        results["llama_judge"] = l
    return results
    