"""Exercise 3: JSON files.

In every function, `path` is a Path, for example DATA_FOLDER / "tickets.json".

save_tickets(tickets, path)
    Writes the list of tickets to the file as JSON, with indent=2.
    Returns nothing.

load_tickets(path)
    Reads the file and returns the list of tickets.

open_ticket_titles(path)
    Returns the titles of the tickets in the file whose "status" is "open",
    in the order they appear. Use load_tickets() inside it.

    For data/tickets.json:
    ->  ["Login fails with valid password",
         "Search returns no results for accents",
         "Password reset link expires at once"]
"""

import json
from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data"

# TODO: write save_tickets, load_tickets and open_ticket_titles


def save_tickets(tickets, path):
    path.write_text(json.dumps(tickets, indent=2))


def load_tickets(path):
    # loaded = []
    loaded = json.loads(path.read_text())
    return loaded


def open_ticket_titles(path):
    # tickets = []
    tickets = load_tickets(path)
    titles = []
    for ticket in tickets:
        if ticket["status"] == "open":
            titles.append(ticket["title"])
    return titles


# When your functions exist, remove the "# " from the start of the lines below and run
# this file. They run only when you run the file, not when the checks import it.
if __name__ == "__main__":
    print(open_ticket_titles(DATA_FOLDER / "tickets.json"))
