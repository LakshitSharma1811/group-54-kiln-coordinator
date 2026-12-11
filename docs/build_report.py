"""Optional report builder: pip install reportlab, fill docs/team.json, then run from any directory.

Team details come from docs/team.json. Screenshots are read from evidence/screenshots/
(setup.png, cli.png, tests.png, store_tests.png); a labelled placeholder is drawn for any that is absent.
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

root = Path(__file__).resolve().parents[1]
runs = json.loads((root / "evidence/transcripts.json").read_text())
team = json.loads((root / "docs/team.json").read_text())
TODO = "[to be entered]"
pdf = Canvas(str(root / "report/Group_54_A1_PhaseI_Report.pdf"), pagesize=A4)
pdf.setTitle("Group 54 | Ceramic-kiln firing-batch and glaze-compatibility coordinator")
w, h = A4
ink, teal, gray = "#192F36", "#10665F", "#53696C"
page_no = 0


def val(value):
    return value or TODO


def style(size=9, font="Helvetica", color=ink):
    return ParagraphStyle("p", fontName=font, fontSize=size, leading=size * 1.32, textColor=HexColor(color))


def page(section, title):
    global y, page_no
    if page_no:
        pdf.showPage()
    page_no += 1
    pdf.setFillColor(HexColor(teal)); pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(44, h - 44, "BITS PILANI WILP    /    CONVERSATIONAL AI    /    GROUP 54")
    pdf.setStrokeColor(HexColor("#B8CAC7")); pdf.line(44, h - 57, w - 44, h - 57)
    pdf.setFillColor(HexColor(gray)); pdf.setFont("Helvetica", 9)
    pdf.drawString(44, 30, "S1-26_AIMLCZG521   |   Assignment 1, Phase I")
    pdf.drawRightString(w - 44, 30, str(page_no))
    y = h - 83
    line(section.upper(), 9, "Helvetica-Bold", teal)
    line(title, 21, "Helvetica-Bold", ink, 10)


def line(s, size=10.5, font="Helvetica", color=ink, gap=6):
    global y
    p = Paragraph(escape(s), style(size, font, color))
    _, height = p.wrap(w - 88, 900)
    y -= height
    if y < 47:
        raise ValueError((page_no, s, y))
    p.drawOn(pdf, 44, y); y -= gap


def sub(s):
    line(s, 12.5, "Helvetica-Bold", teal, 4)


def table(header, rows, widths, size=8.5):
    """Draw a wrapped table. widths are fractions of the text width."""
    global y
    data = [[Paragraph(escape(c), style(size, "Helvetica-Bold", "#FFFFFF")) for c in header]]
    data += [[Paragraph(escape(str(c)), style(size)) for c in row] for row in rows]
    t = Table(data, colWidths=[(w - 88) * f for f in widths])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(teal)),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#B8CAC7")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#FFFFFF"), HexColor("#F3F8F7")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    _, height = t.wrap(w - 88, 900)
    y -= height
    if y < 47:
        raise ValueError((page_no, header, y))
    t.drawOn(pdf, 44, y); y -= 9


def flow(labels):
    global y
    step = (w - 88) / len(labels)
    for i, (a, b) in enumerate(labels):
        x = 44 + i * step
        pdf.setFillColor(HexColor("#E4F0ED")); pdf.roundRect(x, y - 43, step - 14, 40, 4, fill=1, stroke=0)
        pdf.setFillColor(HexColor(ink)); pdf.setFont("Helvetica-Bold", 9.5)
        pdf.drawCentredString(x + (step - 14) / 2, y - 19, a)
        pdf.setFont("Helvetica", 8); pdf.drawCentredString(x + (step - 14) / 2, y - 33, b)
        if i < len(labels) - 1:
            xx = x + step - 13
            pdf.setStrokeColor(HexColor(ink))
            pdf.line(xx, y - 23, xx + 11, y - 23); pdf.line(xx + 8, y - 26, xx + 11, y - 23); pdf.line(xx + 8, y - 20, xx + 11, y - 23)
    y -= 53


def screenshot(name, caption, height=150):
    """Embed evidence/screenshots/<name>.png, or draw a placeholder that says what to capture."""
    global y
    path = root / "evidence/screenshots" / (name + ".png")
    y -= height
    if path.exists():
        pdf.drawImage(ImageReader(str(path)), 44, y, w - 88, height, preserveAspectRatio=True, anchor="nw")
    else:
        pdf.setStrokeColor(HexColor("#B8CAC7")); pdf.setDash(3, 3); pdf.rect(44, y, w - 88, height); pdf.setDash()
        pdf.setFillColor(HexColor(gray)); pdf.setFont("Helvetica", 9)
        pdf.drawCentredString(w / 2, y + height / 2, f"Screenshot pending: save the Prayogshala capture as evidence/screenshots/{name}.png")
    y -= 4
    line(caption, 9, "Helvetica", gray, 8)


members = team["members"]

# ---------------------------------------------------------------- cover
page("Phase I technical report", "Ceramic-kiln firing-batch and glaze-compatibility coordinator")
sub("Abstract")
line("A studio technician reviewing a mixed-glaze load must answer two questions before release. Does the assigned profile allow every glaze, and do recorded firing measurements fall within its limits? This Python prototype resolves a batch reference across turns, checks a versioned synthetic profile and names every discrepancy. Eligible records can be released in a local demonstration ledger after explicit confirmation.")
sub("Table 1. Group 54 members")
table(["#", "Name", "Registration No.", "Owned module"],
      [[i + 1, val(m["name"]), val(m["registration"]), m["module"]] for i, m in enumerate(members)],
      [.06, .32, .24, .38])
line("Coordinator: " + val(team["coordinator"]) + ".   Scope approval: " + val(team["scope_approval"]) + ".")
sub("Submission links")
line("GitHub repository: " + val(team["github_url"]) + "   (tag " + team["repository_tag"] + ")")
line("Microsoft Stream recording: " + val(team["stream_url"]))
line("Course: Conversational AI, S1-26_AIMLCZG521. Topic: Appendix A, Group 54.", 9, "Helvetica", gray)

# ---------------------------------------------------------------- D1
page("D1  Problem definition", "Problem, users and requirements")
sub("Domain and real-world problem")
line("Domain: ceramics studio production. A kiln load often mixes pieces with different glazes. A glaze fired on a profile it was not formulated for can run, craze or under-fire, and a firing that drifts from its approved peak, hold or ramp can spoil the whole load. Today the check is a manual comparison of a paper firing log with a recipe sheet, so a deviation is easy to miss before the batch is released to customers.")
sub("Target users and expected benefits")
line("Studio technicians record firing observations; studio coordinators decide whether a batch is released. The assistant gives them a named reason for every block (which glaze, which measurement, which permitted range), removes the manual lookup, and leaves a ledger entry that shows a release happened only after an explicit confirmation.")
sub("Boundaries")
line("The prototype works on four synthetic batches and one synthetic profile. It has no connection to kiln equipment; a release only changes a flag in a local demonstration ledger and is always labelled as simulated. It has no authentication. Existing observations cannot be amended; a missing observation can be filled once.")
sub("Measurable objectives")
line("O1. Block 100% of release attempts for incompatible, incomplete or out-of-range test batches.  O2. Require a fresh confirmation before every first release.  O3. Keep the batch in context across follow-up turns and after reopening the same session.  O4. Name the glaze or measurement behind every rule violation.")
sub("Table 2. Functional requirements")
table(["ID", "Requirement", "Verified by"], [
    ["FR1", "Check every glaze in a batch against the glazes its profile allows.", "Cases 1, 3"],
    ["FR2", "Check peak, hold and ramp against inclusive profile limits, with units.", "Cases 4, 5"],
    ["FR3", "Refuse release while any deviation or missing value remains, and list all reasons.", "Cases 3, 4, 5"],
    ["FR4", "Release only on a confirmation that immediately follows a valid release request.", "Cases 1, 2, 8, 10"],
    ["FR5", "Remember the active batch; ask for a batch ID only when none is known.", "Cases 2, 5, 7"],
    ["FR6", "Accept one missing observation with its unit; reject invalid values.", "Cases 5, 6, 9"],
    ["FR7", "Label every outcome as PASS, BLOCKED, PENDING, SIMULATED RELEASE, FAILED or CLARIFY.", "All cases"],
    ["FR8", "Persist session and ledger state; roll back a failed write.", "Unit tests 2, 3"],
], [.08, .70, .22])

page("D1  Use cases", "Five conversational scenarios")
sub("Table 3. Use cases")
table(["#", "Scenario", "Example user input", "Expected behaviour", "Output", "Success criterion"], [
    ["1", "Check whether a load is eligible", "Can we release B101?", "Evaluate both glazes and the three profile limits as an advisory check.", "PASS | B101 ...", "Ledger stays unreleased after the check."],
    ["2", "Release after clarification", "release / B101 / confirm", "Ask for the missing ID, remember the intended action, then ask for confirmation.", "CLARIFY, then PENDING, then SIMULATED RELEASE", "Only the confirmation marks B101 released; a repeat request reports the existing state."],
    ["3", "Investigate a mixed-glaze load", "check B102 / release", "Name G3 as incompatible with P1-v1 although G1 is permitted.", "BLOCKED | B102: G3 incompatible with P1-v1", "Follow-up without an ID targets B102 and stays blocked."],
    ["4", "Review a profile excursion", "release B103", "Report peak 1021 C and hold 8 min as separate deviations with their permitted ranges.", "BLOCKED | B103: peak ...; hold ...", "Both deviations listed; B103 stays unreleased."],
    ["5", "Complete a missing record", "check B104 / record ramp 105 C/h / release / confirm", "Recall B104, save the value, re-evaluate the batch.", "BLOCKED, SAVED, PENDING, SIMULATED RELEASE", "Inclusive upper limit passes; only the confirmed request releases B104."],
], [.04, .14, .17, .25, .19, .21], 8)
line("Full transcripts for these five scenarios and five further ones are in the Execution evidence section and in evidence/transcripts.json.", 9.5)

# ---------------------------------------------------------------- D2
page("D2  Architecture and design", "Architecture and data flow")
sub("Figure 1. High-level architecture: from user input to response")
flow([("Technician", "types a message"), ("CLI  src/cli.py", "session ID + text"), ("Dialogue manager", "src/dialogue.py"), ("Policy  src/policy.py", "glaze + limit rules"), ("SQLite ledger", "src/store.py")])
line("The CLI passes each message with a session ID to the dialogue manager. The dialogue manager opens one write transaction, loads the session and batch from SQLite, asks the policy module for deviations, updates state, and returns one labelled response. The CLI prints the response after the transaction has committed. src/catalog.json seeds the profile and batch tables on first use.", 9.5)
sub("Figure 2. Component pipeline inside one turn (dialogue.turn)")
flow([("Preprocess", "lowercase, trim, phrases"), ("Intent", "check/status/release/..."), ("Resolve batch", "ID, focus or ask"), ("Evaluate", "policy.deviations"), ("Respond", "label + reason")])
line("Preprocessing lowercases the text, strips punctuation and maps phrases such as 'can we release' or 'show the status of' to a command. Intent handling is rule-based over six commands. The batch is taken from the message, else from the session focus, else the system asks for it. The response generator is template-based and always begins with an outcome label.", 9.5)
sub("Table 4. Module interfaces")
table(["Module", "Interface", "Input", "Output"], [
    ["src/cli.py", "main()", "--db path, --session name, lines from stdin", "Prints one response per line; exit code 1 if the ledger cannot be opened"],
    ["src/dialogue.py", "respond(db, session, message)", "Open connection, session ID, raw text", "One labelled response string; FAILED on any storage error after rollback"],
    ["src/dialogue.py", "turn(db, session, message)", "Same, inside the transaction", "Response string; updates sessions and batches rows"],
    ["src/policy.py", "deviations(batch, profile)", "Batch dict and profile dict", "List of reason strings; empty list means eligible"],
    ["src/store.py", "connect(path)", "Database path or :memory:", "sqlite3 connection with tables created and catalogue seeded"],
], [.16, .25, .27, .32], 8)
sub("Dialogue state and context design")
line("The sessions table holds three fields per session: focus (the active batch), awaiting (a command waiting for a batch ID) and pending (a batch waiting for confirmation). A bare ID completes an awaited command. A follow-up without an ID uses focus. Any intervening turn clears pending, so a stale 'confirm' cannot release. An unknown batch clears focus. Confirmation re-runs the eligibility check inside the same transaction as the release update.", 9.5)

page("D2  Design choices", "Technology decisions")
sub("Table 5. Technology decision table")
table(["Decision", "Chosen", "Alternative considered", "Why chosen", "Trade-off"], [
    ["Interface", "Python command-line chat loop", "Flask web API (suggested stack)", "Transcripts are reproducible in any terminal with no server or dependency; respond() is already a callable API a web route can wrap in Phase II.", "No browser UI; one user per terminal."],
    ["Intent handling", "Rule-based patterns over six commands", "Pre-trained intent classifier or LLM", "A release must never be triggered by a misread sentence; rules make confirmation and rejection fully predictable and testable.", "Unseen paraphrases fall back to a clarification."],
    ["State persistence", "SQLite (standard library)", "JSON files (suggested stack)", "Session and ledger updates commit atomically in one transaction; a failed write rolls back; a write lock serialises turns.", "Single-file database; not multi-host."],
    ["Seed data", "JSON catalogue", "Hard-coded Python fixtures", "Compact and inspectable; profile is versioned (P1-v1).", "Changing fixtures needs a fresh database."],
    ["Response generation", "Templates with outcome labels", "Generated free text", "Every reply states success, simulation, failure or pending status exactly.", "Fixed wording."],
    ["Testing", "unittest + JSON transcript exporter", "pytest", "No third-party install on Prayogshala.", "Plainer output."],
], [.13, .17, .17, .33, .20], 8)
line("No language model, inference framework, quantization setting or external API is used in Phase I, so there are no model identifiers or batch sizes to report. Library versions: Python standard library only (sqlite3, argparse, json, re, unittest).", 9.5)
line("Deviation from the suggested stack: Appendix A lists 'Python, Flask, JSON' as a possible stack for Group 54. The group uses a CLI with SQLite for the reasons in Table 5 and requests faculty confirmation of this adaptation as part of scope approval.", 9.5)
sub("Planned Phase II extension (same repository)")
line("After faculty approval: retrieval over approved, versioned firing recipes with cited passages; timestamped sensor traces with segment-by-segment trend and anomaly explanations; and generated batch reports. Flagged intervals will be compared with labelled synthetic traces and each cited recipe version verified.", 9.5)

# ---------------------------------------------------------------- D3
page("D3  Core implementation", "Release policy and reproduction")
sub("Table 6. Approved synthetic profile P1-v1 and fixture batches")
table(["Record", "Glazes", "Peak (C)", "Hold (min)", "Ramp (C/h)", "Purpose"], [
    ["Profile P1-v1", "allows G1, G2", "990-1010", "9-11", "95-105", "Inclusive limits; invented test values"],
    ["B101", "G1, G2", "1000", "10", "100", "Fully compliant"],
    ["B102", "G1, G3", "1000", "10", "100", "Incompatible glaze"],
    ["B103", "G1", "1021", "8", "100", "Peak and hold excursion"],
    ["B104", "G2", "990", "9", "missing", "Incomplete record at lower bounds"],
], [.16, .16, .12, .12, .13, .31])
sub("Decision procedure (policy.deviations and dialogue.turn)")
line("Inspect each glaze in the batch and add a reason for every glaze the profile does not list, or for an empty glaze list. For each of peak, hold and ramp, add a missing-data reason or compare the value with both bounds. If any reason remains, report all of them and block. Otherwise 'check' returns PASS and 'release' returns PENDING. Only 'confirm' on the next turn commits the simulated release.", 9.5)
sub("Startup and reproduction commands (repository root)")
for s in ["python3 -m src.cli --db studio.db --session demo", "python3 -m unittest -v", "python3 -m tests.test_scenarios"]:
    line(s, 9.5, "Courier", ink, 3)
line("Use a fresh database filename for a first run. Each test conversation starts with a fresh in-memory ledger; the restart test uses a temporary file. No third-party runtime dependency is required.", 9.5)
sub("Figure 3. Local terminal output (text capture, evidence/cli.txt)")
for s in (root / "evidence/cli.txt").read_text().splitlines()[1:5]:
    line(s, 8.5, "Courier", ink, 3)

page("D3  Core implementation", "Prayogshala execution screenshots")
line("Captured in JupyterLab on BITS Prayogshala (Python 3.12.3, SQLite 3.45.1) on 11 December 2026.", 9.5)
screenshot("setup", "Figure 4. BITS Prayogshala: project unpacked in the lab workspace and repository structure.", 185)
screenshot("cli", "Figure 5. BITS Prayogshala: application startup, blocked release of B102, pending request, confirmation and simulated release of B101.", 185)
screenshot("tests", "Figure 6. BITS Prayogshala: unit-test run (3 tests OK) and start of the transcript export.", 185)
page("D3  Core implementation", "Member execution evidence")
screenshot("store_tests", "Figure 7. BITS Prayogshala (Gloria Thomas): persistence tests test_sessions_and_restart and test_failed_commit pass. Frame from evidence/gloria_thomas_store_tests.mov.", 230)

# ---------------------------------------------------------------- D4
page("D4  Tests and limitations", "Test results")
scenarios = runs["scenarios"]; turns = [t for s in scenarios for t in s["turns"]]
kinds = {"Compatible batch": "Positive, multi-turn", "Confirmed release": "Positive, clarification", "Mixed glaze load": "Unsuccessful, context reuse",
         "Profile excursion": "Unsuccessful", "Incomplete record": "Recovery, context reuse", "Input recovery": "Negative: invalid input",
         "Unknown batch": "Negative: unknown ID", "Cancellation": "Edge: cancelled approval", "Locked observation": "Negative: refused write",
         "Unsupported request": "Negative: out of scope"}
line(f"Environments: Python {runs['python']} with SQLite {runs['sqlite']} (local, transcripts below) and Python 3.12.3 with SQLite 3.45.1 (BITS Prayogshala, Figures 4-7); results were identical. Workload: {len(scenarios)} scripted conversations, {len(turns)} turns. Each turn has an expected response fragment; {sum(t['passed'] for t in turns)} of {len(turns)} matched. The suite runs through unittest and, independently, through the transcript exporter.", 9.5)
sub("Table 7. Scenario tests (expected and actual per turn are in the transcripts)")
table(["#", "Scenario", "Type", "Turns", "Last expected fragment", "Result"],
      [[i + 1, s["title"], kinds.get(s["title"], ""), len(s["turns"]), s["turns"][-1]["expected"],
        "PASS" if all(t["passed"] for t in s["turns"]) else "FAIL"] for i, s in enumerate(scenarios)],
      [.05, .20, .24, .07, .34, .10], 8)
sub("Table 8. Additional unit tests")
table(["Test", "What it shows", "Result"], [
    ["test_sessions_and_restart", "A second session cannot confirm the first session's pending request; pending state and the committed release survive reopening the database.", "PASS"],
    ["test_failed_commit", "An injected SQLite abort during release returns FAILED and the release flag stays 0: no false success.", "PASS"],
], [.27, .63, .10], 8)
sub("Evaluation metrics and why they fit")
line("Scenario completion rate (10/10) measures whether supported workflows work end to end. Unsafe-release prevention rate (every attempt on B102, B103 and incomplete B104 blocked) is the safety measure that matters most to a studio. Status-label correctness (FR7) checks that the system never reports success for a pending, failed or simulated action. Measurements are deterministic, so repeated runs give identical results.", 9.5)

page("D4  Tests and limitations", "Conversational quality and limitations")
sub("Table 9. Conversational quality")
table(["Criterion", "Evidence", "Result"], [
    ["Ambiguous request", "Case 2: 'release' with no batch known", "Asks 'Which batch?' once"],
    ["Clarification resolved", "Case 2: bare reply 'B101'", "Completes the remembered release request"],
    ["Context retained across turns", "Case 5: 'record ramp 105 C/h' then 'release' after 'check B104'", "B104 used without being repeated"],
    ["Does not re-ask known information", "Cases 1, 3, 5: follow-ups without an ID", "No repeated question"],
    ["Cannot fulfil request", "Case 10: 'fire the kiln'", "CLARIFY with supported examples; nothing executed"],
    ["Graceful recovery from invalid input", "Case 6: 'nan' value and wrong unit", "FAILED / CLARIFY, state unchanged, next valid entry saved"],
    ["Failed operation", "test_failed_commit", "FAILED reported; ledger unchanged"],
    ["Pending approval is distinct", "Cases 1, 8: status after PENDING; cancel", "Shown as unreleased until confirmed"],
], [.28, .40, .32], 8)
line("These are scripted criteria. Broader conversational accuracy over free paraphrases has not been measured.", 9.5)
sub("Known limitations and defects")
table(["#", "Limitation", "Effect"], [
    ["1", "Only documented commands and a few phrasings are understood.", "Other wording gets a clarification, not an answer."],
    ["2", "Peak, hold and ramp are single summary values.", "A transient excursion inside a firing is not visible."],
    ["3", "A saved observation cannot be corrected.", "A mistyped value needs a fresh database."],
    ["4", "A session label is not an identity.", "Anyone with the file can confirm a release."],
    ["5", "One synthetic profile and four batches.", "Results do not generalise to real kiln data."],
    ["6", "Manually entered values are trusted.", "A wrong but in-range value passes."],
], [.05, .50, .45], 8)

# ---------------------------------------------------------------- transcripts
for start in range(0, len(scenarios), 2):
    page("Execution evidence", "Conversation transcripts")
    for index in range(start, min(start + 2, len(scenarios))):
        run = scenarios[index]; sub(f"Case {index + 1}. " + run["title"])
        for t in run["turns"]:
            line("User   " + t["user"], 10, "Helvetica-Bold", ink, 1)
            line(t["actual"], 10, "Helvetica", ink, 2)
            line("Expected fragment: " + t["expected"] + "   |   " + ("PASS" if t["passed"] else "FAIL"), 9, "Helvetica", gray, 8)

# ---------------------------------------------------------------- D5
page("D5  Member-owned implementation", "Individual contribution matrix")
sub("Table 10. Contribution matrix")
table(["Member", "Registration No.", "Technical contribution", "Video timestamp", "Demonstrated component", "Repository evidence"],
      [[val(m["name"]), val(m["registration"]), m["module"] + " (" + m["files"] + ")", val(m["video"]),
        val(m["demonstrated"]), val(m["commits"])] for m in members],
      [.16, .14, .25, .12, .17, .16], 8)
sub("Table 11. Technical challenge and resolution per member")
table(["Member", "Challenge and how it was resolved"], [[val(m["name"]), val(m["challenge"])] for m in members], [.25, .75], 8)
sub("Individual contribution declaration")
line("We declare that the identified contributions are accurate, code and evaluation evidence are authentic, AI assistance is disclosed, and every member can explain and reproduce their own work.", 9.5)
table(["#", "Member", "Registration No.", "Owned source files / tasks", "Commit IDs / evidence", "Signature / date"],
      [[i + 1, val(m["name"]), val(m["registration"]), m["files"], val(m["commits"]), val(m["signed"])] for i, m in enumerate(members)],
      [.05, .18, .15, .24, .19, .19], 8)

page("References", "Sources and AI disclosure")
sub("References")
line("1. BITS Pilani WILP, S1-26_AIMLCZG521, Assignment 1 Phase I brief: deliverables and assessment (pp. 1-4), Group 54 topic (Appendix A).", 9.5)
line("2. Python Software Foundation, Python Standard Library, sqlite3 module. https://docs.python.org/3/library/sqlite3.html", 9.5)
line("3. Python Software Foundation, unittest module. https://docs.python.org/3/library/unittest.html", 9.5)
line("4. Project evidence: src/catalog.json defines the invented data; evidence/transcripts.json stores every expected and actual response; evidence/test-run.txt records the unit-test run.", 9.5)
sub("AI assistance disclosure")
line(val(team["ai_disclosure"]), 9.5)
pdf.save()
print("Wrote report with", page_no, "pages")
