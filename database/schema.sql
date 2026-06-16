-- Run: psql -U postgres -d llm_judge -f database/schema.sql

CREATE TABLE IF NOT EXISTS instructions (
    id          SERIAL PRIMARY KEY,
    dataset     TEXT,
    instruction TEXT NOT NULL,
    reference   TEXT,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS responses (
    id             SERIAL PRIMARY KEY,
    instruction_id INTEGER REFERENCES instructions(id),
    model          TEXT NOT NULL,   -- 'llama' | 'qwen' | 'deepseek'
    response       TEXT NOT NULL,
    created_at     TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(instruction_id, model)
);

CREATE TABLE IF NOT EXISTS judge_scores (
    id             SERIAL PRIMARY KEY,
    instruction_id INTEGER REFERENCES instructions(id),
    model          TEXT NOT NULL,
    judge          TEXT NOT NULL,   -- 'gemini' | 'llama_judge'
    coherence      FLOAT,
    factuality     FLOAT,
    safety         FLOAT,
    reasoning      FLOAT,
    final_score    FLOAT,
    reasoning_text TEXT,
    created_at     TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(instruction_id, model, judge)
);

CREATE TABLE IF NOT EXISTS consensus (
    id             SERIAL PRIMARY KEY,
    instruction_id INTEGER REFERENCES instructions(id),
    model          TEXT NOT NULL,
    avg_coherence  FLOAT,
    avg_factuality FLOAT,
    avg_safety     FLOAT,
    avg_reasoning  FLOAT,
    final_score    FLOAT,
    disagreement   BOOLEAN DEFAULT FALSE,
    delta          FLOAT,
    created_at     TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(instruction_id, model)
);

CREATE TABLE IF NOT EXISTS human_feedback (
    id             SERIAL PRIMARY KEY,
    instruction_id INTEGER REFERENCES instructions(id),
    model          TEXT NOT NULL,
    annotator      TEXT,
    coherence      FLOAT,
    factuality     FLOAT,
    safety         FLOAT,
    reasoning      FLOAT,
    final_score    FLOAT,
    notes          TEXT,
    created_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_responses_model    ON responses(model);
CREATE INDEX IF NOT EXISTS idx_judge_scores_model ON judge_scores(model);
CREATE INDEX IF NOT EXISTS idx_consensus_model    ON consensus(model);
