# Campaign planner agent

Plans how to spend a client's campaign budget for each request in `dataset/`, and writes one row per request to `output.csv`.

A language model makes every decision: which reports count, which ads qualify, in what order to fund them, and what to test next. Code looks up records, does the arithmetic and rejects plans that break a rule.

## Set up

You need:

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/), or pip
- an API key for Sarvam AI, or for another provider (see [Use another model](#use-another-model-or-provider))
- ffmpeg, only to read new images or videos

1. Put this folder at `code/` inside the challenge repository, next to `dataset/`. To keep the data elsewhere, set `DATASET_DIR` as an environment variable.
2. Open a terminal in `code/` and install the dependencies:

   ```bash
   uv sync
   ```

   With pip instead, run `python3 -m venv .venv`, then `.venv/bin/pip install -r requirements.txt`. Use `.venv/bin/python` wherever this README says `uv run python`.
3. Copy `.env.example` to `.env` in the repository root, one level above `code/`, and fill in `SARVAM_API_KEY`. An environment variable with the same name also works.
4. Check the setup. This makes one small call to each model:

   ```bash
   uv run python main.py --check
   ```

## Reproduce output.csv

```bash
uv run python main.py
```

This plans all 500 cases and writes `output.csv` at the repository root once every case has a plan. With the default models it takes over an hour, because Sarvam limits calls per minute. See `evaluation/usage_report.md` for the cost of the submitted run.

Finished cases are kept in `build/plans/`, so a stopped run continues where it left off. Delete that folder for a fresh run. A run stops starting new cases after INR 280. Change that with `--max-inr`.

### How the submitted file was made

All 500 cases were planned in one full run. The evaluator and a manual review then found gaps, mostly unsupported test costs, missing creative entries and blank net values. The tools and checks were improved, and the 174 flagged cases were planned again by the agent.

Comparing the two runs showed two artwork cases had got worse, `case_409` and `case_451`. The instructions for reading approval notes were tightened, replaced notes are now labelled, and one image was read again because its description had missed a tipping dresser. The agent then planned both cases again. No row was edited by hand. A fresh run uses the improved version for every case.

`evaluation/usage_report.md` lists the replanned cases and includes the plans they replaced. The evaluator chose which cases to replan, so its pass count is not an independent score.

As a separate check, a fresh Claude agent decided 100 randomly chosen cases from the raw evidence, without seeing this system's code, plans or results. Its budget split matched in all 100.

To try a few cases first:

```bash
uv run python main.py --cases case_36 case_52
```

Review the results:

```bash
uv run python evaluation/main.py
```

This writes `evaluation/evaluation.md` and `evaluation/usage_report.md`. It reads the plans in `build/plans/` and the traces in `build/traces/`. The traces from the submitted run are in `traces/`, and their plans are in `traces/plans/`.

## Use another model or provider

The agent works with chat APIs that follow the OpenAI format and support tool calling. Set these in `.env` or the environment, then run `main.py --check`:

| Setting | What it does | Default |
| --- | --- | --- |
| `LLM_API_KEY` | Key for the provider. Used before `SARVAM_API_KEY` | none |
| `LLM_BASE_URL` | The provider's API address | `https://api.sarvam.ai/v2` |
| `PLANNER_MODEL` | Plans every case | `glm5.3-flash` |
| `REVIEWER_MODEL` | Second opinion on creative cases. `none` turns it off | `deepseekv4.1-flash-1017` |
| `VISION_MODEL` | Reads images and video frames. Must accept images | `glm5.3-flash` |
| `REASONING_EFFORT` | Sent as `reasoning_effort`. `default` leaves it out | `low` |
| `REQUESTS_PER_MINUTE` | Call limit for each model role | `48` |
| `MODEL_PRICES_INR` | Prices for models not in `agent/config.py`. Without them, cost shows as 0 and `--max-inr` has no effect | none |

The planner doesn't need to see images, because the creative notes are already written. If a provider rejects `temperature`, `max_tokens`, `reasoning_effort` or `tool_choice`, the agent retries without it.

Only Sarvam's API was tested live: GLM-5.3 Flash, DeepSeek V4.1 Flash and Sarvam 105B on worked samples, and Gemma 4 with the setup check only. Other providers should work but are untested. Results will differ from the submitted `output.csv`.

## Other commands

- `uv run python read_creatives.py` reads any ad image or video not yet in `creative_notes.json`. All files are already read, so this normally does nothing. It needs ffmpeg.
- `uv run python evaluation/try_samples.py` runs the planner on the 37 worked samples and compares allocations.
- `uv run python -m unittest discover tests` runs the tests.
- `uv run python -m agent.trace_view <run>` turns a trace folder into one HTML page.

## How a case is planned

1. `agent/evidence.py` loads the case and removes every record reported after the request's `as_of` date.
2. `agent/planner.py` gives the request and client brief to GLM-5.3 Flash, with eleven tools from `agent/tools.py`.
3. The model reads the evidence, picks the reports that settle each result, and asks for metrics, budget fills or test costs.
4. `submit_plan` rejects a plan that breaks a limit. It also asks about facts the plan may have missed, such as a passing ad with room while money is left, or a better combination of fixed bookings. The model then revises or defends the plan.
5. If a case has artwork, footage or approval conditions, DeepSeek V4.1 Flash plans it separately. The planner then sees both plans. If they fund different things, it decides again. If they fund the same ads, it checks both explanations against the evidence and writes the final plan (`agent/pipeline.py`).

Ad images and video frames were read once by GLM-5.3 Flash into `creative_notes.json`. Videos are sampled every half second for the first five seconds, then every second, and at the middle of each reported segment. The notes cannot describe audio.

## How comparisons are used

The model sees each arm's real deliveries, audience, button, copy and the part of a video that played. It may credit one element only if the test isolated it and both arms reached the same eligible audience. A finished test never overrides the secondary limit. Proposed tests change one thing, name what stays fixed, and judge both metrics. Peer ads give ideas, not benchmarks.

## How the evaluator works

For each case it checks that the agent opened the evidence, that cited sources were visible at the cutoff, that metrics match a recalculation, and that the money respects every limit. It also checks that quoted figures trace to a tool result, and that test costs and follow-up tests fit the request. It compares the allocation with `agent/solver.py`, a separate rules version the planner never sees. Creative cases are rechecked after removing the ads the model rejected on creative grounds, because rules code cannot read artwork.

## Traces

Every model call records its new prompt messages, thinking, reply, tool calls, time, tokens and cost. Each line in a trace file is one event. `run.json` holds the system prompt and tool definitions shared by the run.

## What can change between runs

Models are not deterministic, even at temperature 0.2, so wording and some close decisions can differ. Costs depend on Sarvam's prices and caching. See `evaluation/usage_report.md` for the submitted run.
