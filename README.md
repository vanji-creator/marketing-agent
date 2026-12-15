# Campaign planner agent

An AI agent that decides how to spend a client's campaign budget. Built for HackerRank Orchestrate December 2026, "Are the Campaigns Working?".

For each of 500 requests it reads the client's reports, works out which ads pass the limits, splits the budget, and writes a short plan with its reasons and what to test next. The result is `output.csv`, one row per request.

## How it works

A language model makes every decision: which reports count, which ads qualify, what order to fund them in, and what to test next. Code does not decide. It looks up records, does the arithmetic and rejects plans that break a rule.

1. **Evidence.** `agent/evidence.py` loads a case and removes every record reported after the request's cutoff date.
2. **Planner.** GLM-5.3 Flash gets the request and eleven tools (`agent/tools.py`) for reading evidence, computing metrics, filling the budget and pricing tests.
3. **Checks.** `submit_plan` rejects plans that break a hard limit. It also asks questions about things the plan may have missed, and the model revises or defends its plan.
4. **Second opinion.** For cases with artwork, footage or approval conditions, DeepSeek V4.1 Flash plans the case separately. If the two plans fund different things, the planner decides again. If they fund the same things, it checks both explanations against the evidence.
5. **Creatives.** Ad images and video frames were read once by a vision model into `code/creative_notes.json`.

Every model call is traced with its prompt, thinking, reply, tool calls, time, tokens and cost.

## Results

| | |
| --- | --- |
| Cases planned | 500 of 500 |
| Own evaluator | 484 pass, 16 flagged for review, 0 fail |
| Cost of the final plans | about INR 199 |

The evaluator was written alongside the agent and reads the rules the same way, so its pass count is not an independent score. An independent Claude agent decided 100 random cases from the raw evidence. Its budget split matched in all 100.

### Known gaps

- `case_642` probably funds the wrong ad. The request allowed a worst-case rule that the agent's hard check rejected, and the evaluator shares that reading.
- The "what would change this plan" explanation appears in only about a quarter of plans, because no check requires it.
- The 37 worked samples were used for tuning, so none were held back as a blind test.

## Repository layout

| Path | What it holds |
| --- | --- |
| `code/` | The agent, evaluator, prompts and tests. Setup and commands are in [code/README.md](code/README.md) |
| `code/agent/` | Evidence loading, planner, tools, checks, tracing |
| `code/evaluation/` | Evaluator, its reports and the cost report |
| `dataset/` | The challenge data |
| `problem_statement.md` | The task |

## Quick start

You need Python 3.12 or later, [uv](https://docs.astral.sh/uv/), and an API key for Sarvam AI or another OpenAI-compatible provider.

```bash
cd code
uv sync
cp .env.example ../.env     # then add your key to ../.env
uv run python main.py --check
uv run python main.py --cases case_36 case_52
```

A full run of all 500 cases takes over an hour because of provider rate limits. See [code/README.md](code/README.md) for other models, evaluation and tracing.

Never commit `.env` or any API key.
