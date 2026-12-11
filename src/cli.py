import argparse
import sqlite3
from contextlib import closing
from .dialogue import HELP, respond
from .store import connect


def main():
    parser = argparse.ArgumentParser(description="Group 54 kiln batch coordinator")
    parser.add_argument("--db", default="kiln.db")
    parser.add_argument("--session", default="studio")
    args = parser.parse_args()
    try:
        with closing(connect(args.db)) as db:
            print("Synthetic kiln ledger | " + HELP + " Type 'quit' to exit.")
            while True:
                try:
                    message = input("> ")
                except EOFError:
                    break
                if message.strip().lower() == "quit":
                    break
                print(respond(db, args.session, message))
    except sqlite3.Error as error:
        parser.exit(1, f"FAILED | Cannot open demo ledger: {error}\n")


if __name__ == "__main__":
    main()
