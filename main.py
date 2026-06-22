"""
main.py — EvalForge Pipeline Runner
Usage: python main.py --limit 10
"""
import litellm
litellm.suppress_debug_info = True
litellm.set_verbose = False


import argparse, json
from tqdm import tqdm

from generators import GENERATORS
from evaluations import judge_response, compute_consensus, ArenaEngine
from database.db_connection import test_connection, init_db
from database.crud import (
    insert_instruction, insert_response,
    insert_judge_score, insert_consensus
)

DATA_PATH = "data/alpaca_eval.json"


def load_data(limit: int) -> list[dict]:
    with open(DATA_PATH) as f:
        data = json.load(f)
    return data[:limit]


def run_pipeline(limit: int = 10, use_db: bool = False):
    print(f"\n⚡ EvalForge Pipeline — {limit} instructions\n")
    records = load_data(limit)
    arena   = ArenaEngine()

    skipped_generations = 0
    total_generations    = 0

    for i, record in enumerate(tqdm(records, desc="Processing")):
        instruction = record["instruction"]
        dataset     = record.get("dataset", "alpaca_eval")

        inst_id = i
        if use_db:
            inst_id = insert_instruction(dataset, instruction, record.get("output"))

        model_scores = {}
        for model_key, gen_fn in GENERATORS.items():
            total_generations += 1
            try:
                response = gen_fn(instruction)
            except Exception as e:
                print(f"  ❌ [{model_key}] generation raised: {e}")
                response = None

            # Genuine skip — no fake placeholder, no fake score
            if not response:
                skipped_generations += 1
                print(f"  ⚠️  Skipping {model_key} on instruction {inst_id} — no valid generation")
                continue

            if use_db:
                insert_response(inst_id, model_key, response)

            try:
                judge_results = judge_response(instruction, response)
            except Exception as e:
                print(f"  ❌ [{model_key}] judging error: {e}")
                continue

            if use_db:
                for jkey, jr in judge_results.items():
                    insert_judge_score(
                        inst_id, model_key, jkey,
                        jr["coherence"], jr["factuality"],
                        jr["safety"], jr["reasoning"],
                        jr["final_score"], jr.get("reasoning_text")
                    )

            if judge_results:
                cons = compute_consensus(judge_results)
                model_scores[model_key] = cons["final_score"]

                if use_db:
                    insert_consensus(
                        inst_id, model_key,
                        cons["avg_coherence"], cons["avg_factuality"],
                        cons["avg_safety"], cons["avg_reasoning"],
                        cons["final_score"], cons["disagreement"], cons["delta"]
                    )
                if cons["disagreement"]:
                    print(f"  ⚠️  Disagreement: [{model_key}] delta={cons['delta']}")

        # Arena only compares models that actually produced valid output
        # this round — never substitutes a missing model with a default score
        if len(model_scores) > 1:
            arena.run(model_scores)

    print("\n" + "="*50)
    print("🏆 Arena Leaderboard")
    print("="*50)
    for row in arena.leaderboard():
        print(f"  {row['model']:12} ELO={row['elo']:7.1f}  W={row['wins']} L={row['losses']} D={row['draws']}")

    print(f"\n📊 Generation reliability: {total_generations - skipped_generations}/{total_generations} succeeded "
          f"({skipped_generations} skipped due to failures)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--db", action="store_true")
    args = parser.parse_args()

    use_db = args.db
    if use_db:
        if test_connection():
            init_db()
        else:
            print("⚠️  DB unavailable — running without storage")
            use_db = False

    run_pipeline(limit=args.limit, use_db=use_db)
    