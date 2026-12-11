# Individual technical evidence — Group 54

| Member | Registration No. | Module and files | Challenge and resolution | Commits | Stream interval | Signature / date |
|---|---|---|---|---|---|---|
| Lakshit Sharma | 2025AA05485 | Glaze and profile rules: src/policy.py, src/catalog.json | (1) Verifying the package on BITS Prayogshala, which runs Python 3.12.3 and SQLite 3.45.1 instead of the local Python 3.14 and SQLite 3.53: re-ran the unit tests, the transcript export and the CLI flow there and confirmed all 36 turns gave identical results (Figures 4-6). (2) Publishing the repository: the first pushes were rejected with HTTP 403 because the machine had cached credentials for a different GitHub account and the first access token was read-only; resolved by putting the account name in the remote URL and issuing a token with repository write scope. | 7005b88 (main, tag assignment-1) | Not recorded | Lakshit Sharma, 11 Dec 2026 |
| Daivik Padmanabhan | 2025AA05838 | Dialogue state and clarification: src/dialogue.py (turn) | Not provided by member | None in repository at tag assignment-1 | Not recorded | Not provided by member |
| Gloria Thomas | 2025AB05159 | Persistence and release transaction: src/store.py, src/dialogue.py (respond) | Verifying the persistence module on BITS Prayogshala, which runs Python 3.12.3 and SQLite 3.45.1 instead of the local Python 3.14 and SQLite 3.53: ran test_sessions_and_restart and test_failed_commit there and confirmed that session state survives a restart and that a failed release write rolls back, with the same results as the local run (Figure 7). | evidence/gloria_thomas_store_tests.mov; no commit by member at tag | Not on Stream; 14-second screen recording in evidence/ | Gloria Thomas, 11 Dec 2026, 22:00 (agreement given to the coordinator) |
| Imroz Nezami | 2025AA05946 | CLI, integration and tests: src/cli.py, tests/test_scenarios.py | Not provided by member | None in repository at tag assignment-1 | Not recorded | Not provided by member |

Coordinator: Lakshit Sharma. Scope approval: agreed within the group by Lakshit Sharma and Gloria Thomas; faculty approval requested with this submission.

The same details are kept in `docs/team.json`, which feeds the report. Update both, then rebuild the report.

## Declaration
We declare that the identified contributions are accurate, code and evaluation evidence are authentic, AI assistance is disclosed, and every member can explain and reproduce their own work.

## AI disclosure
Google Gemini was used to generate the initial design, source code, synthetic catalogue, tests, report and documentation from the assignment brief and a request to build the Group 54 topic. Anthropic Claude (Claude Code) was then used to review the package against the brief, restructure this report into the required tables and sections, and re-run the tests. AI-generated components: src/, tests/, docs/build_report.py, README.md and the report text. Member work is identified by the commits and evidence in Table 10; execution on BITS Prayogshala and repository publication were carried out by Lakshit Sharma.
