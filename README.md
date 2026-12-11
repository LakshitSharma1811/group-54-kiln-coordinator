# Group 54 • Ceramic-kiln batch coordinator
A conversational Python CLI for a studio technician reviewing a synthetic firing ledger. The release operation changes a local record. The program has no equipment connection.

## Run from the repository root
Requires Python 3.9+ with sqlite3, a terminal and a writable local directory. No model, accounts, packages or downloads are required.
```sh
python3 -m src.cli --db kiln.db --session studio
```
Try `check B102` (G3 is incompatible), then `release B101` (pending), `confirm` (simulated release) and `status` (released). Use `quit` to exit. Use a new database filename for a fresh exercise. Reopening the same file and session retains state. Independent users must choose different session names. The seed catalogue loads missing rows at startup. Use a fresh database after changing the synthetic fixtures.

## Expected input and output
| You type | The assistant replies |
|---|---|
| `check B102` | `BLOCKED \| B102: G3 incompatible with P1-v1` |
| `release B101` | `PENDING \| B101 passed. Type 'confirm' to release the demo record or 'cancel'.` |
| `confirm` | `SIMULATED RELEASE \| B101 marked released in the local demo ledger.` |
| `status` | `STATUS \| B101 released; profile P1-v1; checks pass` |
| `fire the kiln` | `CLARIFY \| Try 'check B101', ...` |

Every reply starts with an outcome label: PASS, BLOCKED, PENDING, SIMULATED RELEASE, SAVED, STATUS, FAILED, CLARIFY or OK.

## Architecture
src/cli.py reads terminal input. src/dialogue.py resolves supported phrases, the active batch, pending confirmation and missing batch IDs. src/policy.py checks every glaze and all three profile limits. src/store.py loads src/catalog.json into SQLite and preserves sessions and batches. Each turn executes in one write transaction. Only a confirmation immediately following a valid release request can change the release flag. A second eligibility check occurs at confirmation.

## Reproduce the evaluation
```sh
python3 -m unittest -v
python3 -m tests.test_scenarios
```
The first command checks dialogue scenarios, session separation, persistence after restart and rollback. The second prints all expected fragments, actual responses and pass flags as JSON. Compare to evidence/transcripts.json. evidence/cli.txt is a separate local CLI smoke run. The report gives fixture definitions and limits. Each scenario starts with a newly seeded in-memory database. Replay transcripts in the CLI using a fresh database for each scenario.

## Limits and ownership
Only the documented expressions and common variants are supported. Source measurements and profiles are synthetic. The program compares peak, hold and ramp summaries, with explicit units and inclusive bounds. It has no authentication, production approval process, telemetry ingestion or continuous time-series validation. Session IDs identify dialogue state only. See CONTRIBUTIONS.md for team evidence and report/ for the technical report. AI assistance is disclosed there.

## Team ownership
| Member | Registration No. | Assigned module | Files |
|---|---|---|---|
| Lakshit Sharma | 2025AA05485 | Glaze and profile rules | src/policy.py, src/catalog.json |
| Daivik Padmanabhan | 2025AA05838 | Dialogue state and clarification | src/dialogue.py (`turn`) |
| Gloria Thomas | 2025AB05159 | Persistence and release transaction | src/store.py, src/dialogue.py (`respond`) |
| Imroz Nezami | 2025AA05946 | CLI, integration and tests | src/cli.py, tests/test_scenarios.py |

## Rebuilding the report
Team details live in `docs/team.json`; Prayogshala screenshots go in `evidence/screenshots/` as `setup.png`, `cli.png` and `tests.png`. Then:
```sh
pip install reportlab
python3 docs/build_report.py
```
The report is written to `report/Group_54_A1_PhaseI_Report.pdf`. The Stream link is in `STREAM_LINK.txt`.
