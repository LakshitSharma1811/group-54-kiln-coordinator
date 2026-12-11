"""One committed transaction per turn. Only an explicit confirmation can release."""
import json
import math
import re
import sqlite3

from .policy import UNITS, deviations

HELP = ("Try 'check B101', 'status B101', 'release B101', 'confirm', 'cancel', "
        "or 'record ramp 100 C/h for B104'. Demo batches: B101-B104.")
TARGET = re.compile(r"\s+(?:for\s+|batch\s+)?(b\d+)$")


def respond(db, session, message):
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT OR IGNORE INTO sessions(id) VALUES(?)", (session,))
            return turn(db, session, message)
    except sqlite3.Error:
        return "FAILED | Storage unavailable. Retry after checking the database."


def turn(db, session, message):
    state = db.execute("SELECT * FROM sessions WHERE id=?", (session,)).fetchone()
    command = " ".join(message.lower().strip(" .?!\n").split())
    if state["awaiting"] and re.fullmatch(r"b\d+", command):
        command = state["awaiting"] + " " + command
    command = re.sub(r"^please ", "", command)
    command = re.sub(r"^can (?:i|we) release ", "check ", command)
    command = re.sub(r"^(?:what is|show) (?:the )?status(?: of)? ", "status ", command)
    target = TARGET.search(command)
    batch_id = target[1].upper() if target else state["focus"]
    if target:
        command = command[:target.start()]
    # Any intervening message invalidates the old confirmation.
    db.execute("UPDATE sessions SET pending=NULL, awaiting=NULL WHERE id=?", (session,))
    if command == "confirm" and not target:
        batch_id = state["pending"]
        if not batch_id:
            return "CLARIFY | No release pending. Which batch should I release?"
    elif command == "cancel" and not target:
        return "OK | Pending request cleared."
    elif command not in ("check", "status", "release") and not command.startswith("record "):
        return "CLARIFY | " + HELP
    if not batch_id:
        db.execute("UPDATE sessions SET awaiting=? WHERE id=?", (command, session))
        return "CLARIFY | Which batch? Reply with a batch ID, for example B101."
    row = db.execute("SELECT * FROM batches WHERE id=?", (batch_id,)).fetchone()
    if row is None:
        db.execute("UPDATE sessions SET focus=NULL, awaiting=? WHERE id=?", (command, session))
        return f"FAILED | Unknown batch {batch_id}. " + HELP
    db.execute("UPDATE sessions SET focus=? WHERE id=?", (batch_id, session))
    batch = json.loads(row["data"])
    profile = db.execute("SELECT spec FROM profiles WHERE id=?", (batch["profile"],)).fetchone()
    if not profile:
        return f"BLOCKED | {batch_id}: approved profile unavailable."
    if command.startswith("record "):
        parts = command.split()
        if len(parts) != 4 or parts[1] not in UNITS or parts[3] != UNITS[parts[1]].lower():
            return "CLARIFY | Use 'record peak 1000 C', 'record hold 10 min' or 'record ramp 100 C/h'."
        field = parts[1]
        try:
            value = float(parts[2])
        except ValueError:
            value = math.nan
        if not math.isfinite(value) or value < 0:
            return "FAILED | Supply a finite, non-negative measurement."
        if row["released"] or batch[field] is not None:
            return "BLOCKED | Existing observations and released records are locked."
        batch[field] = value
        db.execute("UPDATE batches SET data=? WHERE id=?", (json.dumps(batch), batch_id))
        return f"SAVED | {batch_id}: {field} {value:g} {UNITS[field]}."
    issues = deviations(batch, json.loads(profile[0]))
    if command == "status":
        status = "released" if row["released"] else "unreleased"
        return f"STATUS | {batch_id} {status}; profile {batch['profile']}; " + ("; ".join(issues) or "checks pass")
    if issues:
        return f"BLOCKED | {batch_id}: " + "; ".join(issues)
    if command == "check":
        return f"PASS | {batch_id}: every glaze and all three measurements match {batch['profile']}."
    if row["released"]:
        return f"STATUS | {batch_id} already released in the demo ledger."
    if command == "release":
        db.execute("UPDATE sessions SET pending=? WHERE id=?", (batch_id, session))
        return f"PENDING | {batch_id} passed. Type 'confirm' to release the demo record or 'cancel'."
    db.execute("UPDATE batches SET released=1 WHERE id=?", (batch_id,))
    return f"SIMULATED RELEASE | {batch_id} marked released in the local demo ledger."
