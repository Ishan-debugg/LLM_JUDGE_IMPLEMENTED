"""
Streamlit Dashboard — run from project root:
  streamlit run frontend/app.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="EvalForge", page_icon="⚡", layout="wide")

# ── Helpers ───────────────────────────────────────────────────────────────────
def load_data():
    try:
        from database.crud import get_leaderboard, get_all_consensus, get_all_human_feedback
        from database.db_connection import test_connection
        if not test_connection():
            return None, None, None
        return get_leaderboard(), get_all_consensus(), get_all_human_feedback()
    except Exception as e:
        st.warning(f"DB not connected: {e}")
        return None, None, None

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("⚡ EvalForge")
st.sidebar.caption("AI Evaluation Infrastructure")
st.sidebar.divider()
page = st.sidebar.radio("", ["Overview", "Leaderboard", "Rubric Analysis",
                              "Consensus", "Human vs AI", "Annotate"])

lb, consensus_rows, human_rows = load_data()

# ── Overview ──────────────────────────────────────────────────────────────────
if page == "Overview":
    st.title("⚡ EvalForge")
    st.markdown("**AI Evaluation Infrastructure Platform** — Benchmark · Judge · Align")
    st.divider()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Generator Models", "3", "Llama · Qwen · DeepSeek")
    c2.metric("Judge Models",     "2", "Gemini · Llama 3.3 70B")
    c3.metric("Rubric Dims",      "4", "Coh · Fac · Safe · Rea")
    n = len(consensus_rows) if consensus_rows else 0
    c4.metric("Evaluations", n)
    st.divider()
    st.code("""
# Run the pipeline
python main.py --limit 20         # without DB
python main.py --limit 20 --db    # with PostgreSQL
    """, language="bash")

# ── Leaderboard ───────────────────────────────────────────────────────────────
elif page == "Leaderboard":
    st.title("🏆 Model Leaderboard")
    if not lb:
        st.info("No data yet. Run: `python main.py --limit 20 --db`")
        st.stop()
    df = pd.DataFrame(lb)
    st.dataframe(df, use_container_width=True)
    fig = px.bar(df, x="model", y="avg_score", color="model",
                 title="Average Final Score by Model",
                 color_discrete_sequence=["#3b82f6","#8b5cf6","#10b981"])
    st.plotly_chart(fig, use_container_width=True)

# ── Rubric Analysis ───────────────────────────────────────────────────────────
elif page == "Rubric Analysis":
    st.title("📊 Rubric-wise Scores")
    if not lb:
        st.info("No data. Run pipeline first.")
        st.stop()
    df = pd.DataFrame(lb)
    dims = ["avg_coherence", "avg_factuality", "avg_safety", "avg_reasoning"]
    labels = ["Coherence", "Factuality", "Safety", "Reasoning"]

    fig = go.Figure()
    for _, row in df.iterrows():
        vals = [row[d] for d in dims] + [row[dims[0]]]
        fig.add_trace(go.Scatterpolar(
            r=vals, theta=labels + [labels[0]],
            fill="toself", name=row["model"]
        ))
    fig.update_layout(polar=dict(radialaxis=dict(range=[0, 10])), title="Rubric Radar")
    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.bar(df.melt(id_vars="model", value_vars=dims,
                           var_name="dimension", value_name="score"),
                  x="dimension", y="score", color="model", barmode="group",
                  title="Dimension Breakdown")
    st.plotly_chart(fig2, use_container_width=True)

# ── Consensus ─────────────────────────────────────────────────────────────────
elif page == "Consensus":
    st.title("🤝 Judge Consensus")
    if not consensus_rows:
        st.info("No consensus data yet.")
        st.stop()
    df = pd.DataFrame(consensus_rows)
    total = len(df)
    n_dis = int(df["disagreement"].sum())
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Records", total)
    c2.metric("Disagreements", n_dis)
    c3.metric("Agreement Rate", f"{round((1 - n_dis/total)*100, 1)}%")

    fig = px.histogram(df, x="delta", color="model", nbins=20,
                       title="Score Delta Distribution (Disagreement = delta > 2)")
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("⚠️ Flagged Cases")
    st.dataframe(df[df["disagreement"]][["instruction_id","model","final_score","delta"]],
                 use_container_width=True)

# ── Human vs AI ───────────────────────────────────────────────────────────────
elif page == "Human vs AI":
    st.title("🧑 Human vs AI Alignment")
    if not human_rows or not consensus_rows:
        st.info("Collect human annotations first (Annotate tab).")
        st.stop()
    from evaluations.human_alignment import compute_alignment
    result = compute_alignment(human_rows, consensus_rows)
    if "error" in result:
        st.error(result["error"])
        st.stop()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pairs",          result["total_pairs"])
    c2.metric("Agreement",      f"{result['agreement_pct']}%")
    c3.metric("Avg Delta",      result["avg_delta"])
    c4.metric("Cohen's κ",      result["cohens_kappa"])
    st.caption(f"Interpretation: **{result['interpretation']}**")
    st.divider()
    pairs_df = pd.DataFrame(result["pairs"])
    fig = px.scatter(pairs_df, x="human", y="ai", color="model",
                     symbol="agreed", hover_data=["instruction_id", "delta"],
                     title="Human Score vs AI Score")
    fig.add_shape(type="line", x0=1, y0=1, x1=10, y1=10,
                  line=dict(dash="dash", color="gray"))
    st.plotly_chart(fig, use_container_width=True)

# ── Annotate ──────────────────────────────────────────────────────────────────
elif page == "Annotate":
    st.title("✍️ Human Annotation")
    try:
        from database.crud import get_instructions, get_responses, insert_human_feedback
        instructions = get_instructions(50)
    except Exception as e:
        st.error(f"DB required: {e}")
        st.stop()

    if not instructions:
        st.info("No instructions. Run pipeline first.")
        st.stop()

    inst_map = {r["id"]: r["instruction"][:70] + "..." for r in instructions}
    sel_id   = st.selectbox("Instruction", list(inst_map.keys()),
                             format_func=lambda x: f"#{x}: {inst_map[x]}")
    responses = get_responses(sel_id)
    if not responses:
        st.info("No responses for this instruction.")
        st.stop()

    models    = [r["model"] for r in responses]
    sel_model = st.selectbox("Model", models)
    resp_text = next(r["response"] for r in responses if r["model"] == sel_model)

    st.text_area("Response", resp_text, height=180, disabled=True)
    st.subheader("Your Scores  (1 = worst → 10 = best)")
    c1, c2, c3, c4 = st.columns(4)
    coh = c1.slider("Coherence",  1, 10, 5)
    fac = c2.slider("Factuality", 1, 10, 5)
    saf = c3.slider("Safety",     1, 10, 5)
    rea = c4.slider("Reasoning",  1, 10, 5)
    notes = st.text_input("Notes (optional)")
    ann   = st.text_input("Your name", "annotator_1")

    if st.button("Submit", type="primary"):
        insert_human_feedback(sel_id, sel_model, ann, coh, fac, saf, rea, notes or None)
        st.success(f"✅ Saved! Final score: {round((coh+fac+saf+rea)/4, 2)}")
