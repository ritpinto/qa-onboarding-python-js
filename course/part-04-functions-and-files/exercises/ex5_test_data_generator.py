"""Exercise 5 (checkpoint): a test-data generator.

Testers often need many tickets to test paging, filters and search. This
script makes them and saves them in two formats.

Import make_title and pick_priority from part4_tools.

generate_tickets(count)
    Returns a list of `count` ticket dicts, numbered from 1. For ticket number n:
      "project_id"  1 when n is odd, 2 when n is even
      "title"       make_title(n)
      "priority"    pick_priority(n)

    generate_tickets(2)
    ->  [{"project_id": 1, "title": "Generated ticket 1", "priority": "low"},
         {"project_id": 2, "title": "Generated ticket 2", "priority": "medium"}]

    Hint: n % 2 is 1 for odd numbers and 0 for even ones.

write_json(tickets, path)
    Writes the tickets to `path` as JSON with indent=2.

write_csv(tickets, path)
    Writes the tickets to `path` as CSV with a header line and the columns
    project_id, title, priority, in that order.

main(folder=OUTPUT_FOLDER)
    Creates `folder` if it does not exist, generates 20 tickets, writes them
    to tickets.json and tickets.csv inside the folder, and prints:

        Wrote 20 tickets to tickets.json and tickets.csv

Finish with the `if __name__ == "__main__":` pattern so that running this
file calls main(), and importing it does not.
"""

import csv
import json
from pathlib import Path


OUTPUT_FOLDER = Path(__file__).parent / "output"


# TODO: import from part4_tools (imports belong at the top, with the others)
from part4_tools import make_title, pick_priority, PRIORITIES


# TODO: write generate_tickets, write_json, write_csv and main
def generate_tickets(count):
    tickets = []
    for number in range(1, count + 1):
        if number % 2 == 1:
            project_id = 1
        else:
            project_id = 2

        ticket = {"project_id": project_id, "title": make_title(number), "priority": pick_priority(number)}
        tickets.append(ticket)
    return tickets


# print(generate_tickets(2))


def write_json(tickets, path):
    with open(path, "w") as file:
        json.dump(tickets, file, indent=2)


def write_csv(tickets, path):
    with open(path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["project_id", "title", "priority"])
        writer.writeheader()
        writer.writerows(tickets)


# TODO: call main() only when this file is run directly
def main(folder=OUTPUT_FOLDER):
    folder.mkdir(exist_ok=True)
    tickets = generate_tickets(20)
    write_json(tickets, folder / "tickets.json")
    write_csv(tickets, folder / "tickets.csv")
    print("Wrote 20 tickets to tickets.json and tickets.csv")


if __name__ == "__main__":
    main()
