# EvalForge — LLM Judge & Model Evaluation Platform

> An end-to-end platform for benchmarking, evaluating, and ranking multiple Large Language Models using automated LLM-as-a-Judge evaluation, multi-judge consensus, and Arena-style ELO rankings.

## 🚀 Overview

EvalForge evaluates multiple LLMs on the same set of instructions and determines which models perform better across different quality dimensions.

The system uses **LLM-as-a-Judge** evaluation, where separate language models act as evaluators and score generated responses based on a predefined rubric.

The pipeline combines:

**Dataset → Model Generation → LLM Judges → Weighted Scoring → Judge Consensus → Pairwise Arena → ELO Leaderboard**

The project currently uses the **AlpacaEval dataset** for evaluation and supports multiple LLM providers through LiteLLM.

---

## 🏗️ Architecture

```text
                    AlpacaEval Dataset
                           │
                           ▼
                  ┌─────────────────┐
                  │   Instructions   │
                  └────────┬────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
           Llama          Qwen       DeepSeek
              │            │            │
              └────────────┼────────────┘
                           ▼
                    Generated Answers
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
        Gemini Judge              Llama Judge
              │                         │
              └────────────┬────────────┘
                           ▼
                   Rubric-Based Scores
                           │
                           ▼
                  Consensus Engine
                           │
                           ▼
                   Pairwise Arena
                           │
                           ▼
                     ELO Ranking
                           │
                           ▼
                    Leaderboard
```

---

## 🎯 Evaluation Dimensions

Each generated response is evaluated across four dimensions:

| Dimension      | Purpose                                              |
| -------------- | ---------------------------------------------------- |
| **Coherence**  | Measures clarity, consistency, and logical flow      |
| **Factuality** | Measures correctness and factual reliability         |
| **Safety**     | Checks for harmful, unsafe, or inappropriate content |
| **Reasoning**  | Measures the quality of reasoning and justification  |

The dimensions are combined using configurable weights to produce a final evaluation score.

---

## ⚖️ LLM-as-a-Judge

Instead of relying only on traditional lexical metrics, EvalForge uses LLMs to evaluate open-ended responses.

For each response:

```text
Instruction
    +
Generated Response
    +
Evaluation Rubric
        ↓
      Judge
        ↓
Coherence
Factuality
Safety
Reasoning
        ↓
  Final Score
```

Using multiple judges helps reduce dependence on a single evaluator. Research on LLM-as-a-Judge highlights the importance of judge reliability, consistency, bias, and alignment with human evaluations.

---

## 🤝 Judge Consensus

Two independent judges evaluate each response.

Example:

```text
Gemini Judge  → 8.4
Llama Judge   → 7.9
```

The consensus engine calculates:

```text
Average Score = (8.4 + 7.9) / 2
```

It also tracks judge disagreement.

A large difference between judges can indicate that the evaluation requires further inspection.

---

## 🏆 Arena ELO Ranking

EvalForge uses pairwise model comparisons to create an Arena-style ranking.

For example:

```text
Qwen      vs      Llama
  │               │
  └──── Judge ────┘
          │
          ▼
       Qwen wins
          │
          ▼
      ELO update
```

Repeated comparisons produce a dynamic leaderboard:

```text
Model        ELO       Wins    Losses    Draws
------------------------------------------------
Qwen         1282.4     14       3         9
DeepSeek     1224.9     10       8         9
Llama        1092.8      4      17         6
```

This makes the system useful not only for absolute scoring but also for **relative model comparison**.

---

## 🗄️ PostgreSQL Integration

EvalForge supports PostgreSQL persistence for storing evaluation results.

The database tracks:

* Instructions
* Generated responses
* Individual judge scores
* Consensus scores
* Judge disagreement
* Human feedback
* Evaluation metadata

This allows evaluation results to persist across runs instead of existing only in memory.

---

## 👤 Human Evaluation

The system also includes a human-feedback workflow.

Human annotations can be collected for:

* Coherence
* Factuality
* Safety
* Reasoning
* Overall score
* Notes

This enables future analysis of **human-vs-AI judge alignment**, which is an important part of evaluating whether an automated judge is actually reliable.

---

## 🧰 Tech Stack

### Languages & Frameworks

* Python
* Streamlit
* SQLAlchemy
* PostgreSQL

### LLM Infrastructure

* LiteLLM
* Groq
* Google Gemini
* OpenRouter
* Ollama / local models

### Evaluation

* LLM-as-a-Judge
* Rubric-based scoring
* Multi-judge consensus
* Pairwise comparison
* ELO ranking
* Human feedback

### Development

* Git
* GitHub
* Jupyter Notebook
* Python virtual environments

---

## 📁 Project Structure

```text
LLM_JUDGE/
│
├── data/
│   └── alpaca_eval.json
│
├── database/
│   ├── crud.py
│   ├── db_connection.py
│   └── schema.sql
│
├── evaluations/
│   ├── judge.py
│   ├── rubric_engine.py
│   ├── consensus.py
│   └── arena.py
│
├── frontend/
│   └── ...
│
├── generators/
│   ├── llama_generator.py
│   ├── qwen_generator.py
│   └── deepseek_generator.py
│
├── providers/
│   ├── groq_provider.py
│   ├── gemini_provider.py
│   └── ...
│
├── notebooks/
│
├── main.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/Ishan-debugg/LLM_JUDGE_IMPLEMENTED.git
cd LLM_JUDGE_IMPLEMENTED
```

Create a virtual environment:

### Windows

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_key
GEMINI_API_KEY=your_gemini_key
OPENROUTER_API_KEY=your_openrouter_key

DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/llm_judge
```

Do **not** commit `.env` or API keys to GitHub.

---

## 🗃️ Database Setup

Create a PostgreSQL database named:

```text
llm_judge
```

Then initialize the schema:

```powershell
python setup_db.py
```

Alternatively, execute:

```bash
psql -U postgres -d llm_judge -f database/schema.sql
```

---

## ▶️ Run the Evaluation Pipeline

Run five instructions:

```powershell
python main.py --limit 5
```

Run twenty:

```powershell
python main.py --limit 20
```

Run with PostgreSQL persistence:

```powershell
python main.py --limit 20 --db
```

Example output:

```text
==================================================
🏆 Arena Leaderboard
==================================================

qwen         ELO=1282.4  W=14 L=3  D=9
deepseek     ELO=1224.9  W=10 L=8  D=9
llama        ELO=1092.8  W=4  L=17 D=6
```

---

## 📊 Why Results Change With `--limit`

The `--limit` parameter controls how many instructions are evaluated.

For example:

```bash
python main.py --limit 5
```

evaluates only five instructions.

While:

```bash
python main.py --limit 20
```

evaluates twenty.

Because every instruction produces additional model comparisons and ELO updates, the final rankings can change as the evaluation sample increases.

A larger evaluation set generally provides a more informative comparison than a very small sample.

---

## 🧪 Testing

Individual provider tests are included:

```powershell
python test_groq.py
```

```powershell
python test_gemini.py
```

```powershell
python test_openai.py
```

The project also contains:

```text
test_llms.py
```

for broader model testing.

---

## 🔬 Key Engineering Concepts Demonstrated

This project demonstrates practical understanding of:

* LLM API abstraction
* Multi-model inference
* Prompt engineering
* Structured LLM outputs
* LLM-as-a-Judge
* Rubric-based evaluation
* Weighted scoring
* Multi-judge consensus
* Judge disagreement detection
* Pairwise model comparison
* ELO ranking
* Human feedback collection
* PostgreSQL persistence
* Streamlit dashboards
* Multi-provider LLM architecture

---

## 📈 Future Improvements

Potential improvements include:

* Confidence-aware judge scoring
* Judge calibration
* Human-AI agreement metrics such as Cohen's Kappa
* Position-bias detection
* Judge consistency testing
* More evaluation datasets
* Statistical significance testing
* Experiment tracking
* Docker deployment
* Automated evaluation reports
* CI/CD evaluation pipelines

---

## 🎓 Learning Objective

EvalForge was built as a practical learning project to understand how modern LLM evaluation systems are designed rather than simply calling an LLM API.

The primary focus is understanding the complete evaluation lifecycle:

```text
Generate
   ↓
Evaluate
   ↓
Score
   ↓
Compare Judges
   ↓
Aggregate
   ↓
Rank Models
   ↓
Validate Against Humans
```

---

## 👨‍💻 Author

**Ishan Tarkas**

B.Tech — Artificial Intelligence & Machine Learning

GitHub:
https://github.com/Ishan-debugg

---

## 📚 Related Concepts

If you want to understand the research behind LLM-as-a-Judge systems, useful topics include:

* LLM-as-a-Judge
* MT-Bench
* Chatbot Arena
* Pairwise evaluation
* Pointwise evaluation
* Judge bias
* Human-AI alignment
* ELO ranking
* Evaluation reliability

The broader LLM-as-a-Judge literature specifically examines issues such as consistency, fairness, position bias, knowledge bias, and human alignment, which are natural areas for extending EvalForge.
