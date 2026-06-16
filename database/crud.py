from sqlalchemy import text
from database.db_connection import get_db


# ── Instructions ─────────────────────────────────────────────────────────────

def insert_instruction(dataset: str, instruction: str, reference: str = None) -> int:
    sql = text("""
        INSERT INTO instructions (dataset, instruction, reference)
        VALUES (:dataset, :instruction, :reference)
        RETURNING id
    """)
    with get_db() as db:
        row = db.execute(sql, {"dataset": dataset, "instruction": instruction, "reference": reference}).fetchone()
        return row[0]

def get_instructions(limit: int = 100) -> list[dict]:
    with get_db() as db:
        rows = db.execute(text("SELECT * FROM instructions LIMIT :n"), {"n": limit}).mappings().all()
    return [dict(r) for r in rows]


# ── Responses ─────────────────────────────────────────────────────────────────

def insert_response(instruction_id: int, model: str, response: str):
    sql = text("""
        INSERT INTO responses (instruction_id, model, response)
        VALUES (:iid, :model, :response)
        ON CONFLICT (instruction_id, model) DO UPDATE SET response = EXCLUDED.response
    """)
    with get_db() as db:
        db.execute(sql, {"iid": instruction_id, "model": model, "response": response})

def get_responses(instruction_id: int = None) -> list[dict]:
    if instruction_id:
        sql = text("SELECT * FROM responses WHERE instruction_id = :iid")
        with get_db() as db:
            rows = db.execute(sql, {"iid": instruction_id}).mappings().all()
    else:
        with get_db() as db:
            rows = db.execute(text("SELECT * FROM responses")).mappings().all()
    return [dict(r) for r in rows]


# ── Judge Scores ──────────────────────────────────────────────────────────────

def insert_judge_score(instruction_id: int, model: str, judge: str,
                       coherence: float, factuality: float, safety: float,
                       reasoning: float, final_score: float, reasoning_text: str = None):
    sql = text("""
        INSERT INTO judge_scores
            (instruction_id, model, judge, coherence, factuality, safety, reasoning, final_score, reasoning_text)
        VALUES
            (:iid, :model, :judge, :coh, :fac, :saf, :rea, :fs, :rt)
        ON CONFLICT (instruction_id, model, judge) DO UPDATE SET final_score = EXCLUDED.final_score
    """)
    with get_db() as db:
        db.execute(sql, {"iid": instruction_id, "model": model, "judge": judge,
                         "coh": coherence, "fac": factuality, "saf": safety,
                         "rea": reasoning, "fs": final_score, "rt": reasoning_text})


# ── Consensus ─────────────────────────────────────────────────────────────────

def insert_consensus(instruction_id: int, model: str, avg_coherence: float,
                     avg_factuality: float, avg_safety: float, avg_reasoning: float,
                     final_score: float, disagreement: bool, delta: float):
    sql = text("""
        INSERT INTO consensus
            (instruction_id, model, avg_coherence, avg_factuality, avg_safety,
             avg_reasoning, final_score, disagreement, delta)
        VALUES
            (:iid, :model, :ac, :af, :as_, :ar, :fs, :dis, :delta)
        ON CONFLICT (instruction_id, model) DO UPDATE SET final_score = EXCLUDED.final_score
    """)
    with get_db() as db:
        db.execute(sql, {"iid": instruction_id, "model": model, "ac": avg_coherence,
                         "af": avg_factuality, "as_": avg_safety, "ar": avg_reasoning,
                         "fs": final_score, "dis": disagreement, "delta": delta})


# ── Human Feedback ────────────────────────────────────────────────────────────

def insert_human_feedback(instruction_id: int, model: str, annotator: str,
                          coherence: float, factuality: float, safety: float,
                          reasoning: float, notes: str = None):
    final = round((coherence + factuality + safety + reasoning) / 4, 2)
    sql = text("""
        INSERT INTO human_feedback
            (instruction_id, model, annotator, coherence, factuality, safety, reasoning, final_score, notes)
        VALUES
            (:iid, :model, :ann, :coh, :fac, :saf, :rea, :fs, :notes)
    """)
    with get_db() as db:
        db.execute(sql, {"iid": instruction_id, "model": model, "ann": annotator,
                         "coh": coherence, "fac": factuality, "saf": safety,
                         "rea": reasoning, "fs": final, "notes": notes})


# ── Analytics ─────────────────────────────────────────────────────────────────

def get_leaderboard() -> list[dict]:
    sql = text("""
        SELECT model,
               COUNT(*)                         AS total,
               ROUND(AVG(final_score)::numeric, 2) AS avg_score,
               ROUND(AVG(avg_coherence)::numeric, 2)  AS avg_coherence,
               ROUND(AVG(avg_factuality)::numeric, 2) AS avg_factuality,
               ROUND(AVG(avg_safety)::numeric, 2)     AS avg_safety,
               ROUND(AVG(avg_reasoning)::numeric, 2)  AS avg_reasoning,
               SUM(disagreement::int)           AS disagreements
        FROM consensus
        GROUP BY model
        ORDER BY avg_score DESC
    """)
    with get_db() as db:
        rows = db.execute(sql).mappings().all()
    return [dict(r) for r in rows]

def get_all_consensus() -> list[dict]:
    with get_db() as db:
        rows = db.execute(text("SELECT * FROM consensus ORDER BY created_at DESC")).mappings().all()
    return [dict(r) for r in rows]

def get_all_human_feedback() -> list[dict]:
    with get_db() as db:
        rows = db.execute(text("SELECT * FROM human_feedback")).mappings().all()
    return [dict(r) for r in rows]
