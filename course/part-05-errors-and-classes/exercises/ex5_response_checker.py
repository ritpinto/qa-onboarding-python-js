"""Exercise 5 (mini-project): an API response checker.

The folder data/responses holds saved responses from Tracklet's
GET /api/tickets/{id}. Each file should contain one ticket. Some are fine,
some break the rules, and one is not JSON at all. Your checker reads every
file and reports the problems.

The constants and CheckerError below are given. Write these six functions.
Build them in this order and try each one before starting the next.

1. load_response(path)
    Reads the file at `path` (a Path) and returns the parsed JSON.
    Raises CheckerError when it cannot, with these messages (path.name is
    the file name without its folder):

        file not found: ticket_99.json
        not valid JSON: broken.json

    Catch FileNotFoundError and json.JSONDecodeError, and raise CheckerError
    in their place (see "Turning one error into another" in the lesson).
    One `try` can have two `except` blocks, one for each error.

2. check_ticket(ticket)
    Takes a ticket dict. Returns a list of problems, each one a string.
    An empty list means the ticket is fine. The checks:

    a. Every field in FIELD_TYPES must be there and have the right type.
           missing field: priority
           wrong type for id: expected int, got str
       FIELD_TYPES["id"] is the type int itself. Pass it to isinstance:
       isinstance(value, FIELD_TYPES["id"]). Its name as text is
       FIELD_TYPES["id"].__name__, which is "int". The name of the type the
       value really has is type(value).__name__, as in the lesson.
    b. "assignee_id" must be there, and be a whole number or None.
           missing field: assignee_id
           wrong type for assignee_id: expected int or null, got str
    c. If "status" is text, it must be one of STATUSES.
           unknown status: done
    d. If "priority" is text, it must be one of PRIORITIES.
           unknown priority: urgent
    e. If "title" is text, it must be 3 to 120 characters long after
       removing spaces from both ends.
           title must be 3 to 120 characters

    A missing field gives one problem, not two: do not also check its type or value.

3. check_file(path)
    Returns the list of problems for one file. When load_response raises
    CheckerError, the list holds that one message as text: str(error) gives
    the text of an error. Otherwise it is what check_ticket returns.

4. check_folder(folder)
    Checks every .json file in the folder, in alphabetical order.
    sorted(folder.glob("*.json")) gives you those paths.
    Returns a dict of file name -> list of problems:

        {"broken.json": ["not valid JSON: broken.json"], "ticket_ok.json": [], ...}

5. format_report(results)
    Takes the dict from check_folder. Returns a list of lines:

        broken.json: FAILED
          - not valid JSON: broken.json
        ticket_ok.json: OK

    One line per file, then one line per problem starting with two spaces,
    a dash and a space.

6. main(folder=RESPONSES_FOLDER)
    Prints the report lines, then a last line counting the files:

        Checked 6 files, 4 with problems

Call main() under `if __name__ == "__main__":`.
"""

import json
from pathlib import Path

RESPONSES_FOLDER = Path(__file__).parent / "data" / "responses"

# field name -> the type its value must have
FIELD_TYPES = {
    "id": int,
    "project_id": int,
    "title": str,
    "description": str,
    "status": str,
    "priority": str,
    "reporter_id": int,
    "created_at": str,
    "updated_at": str,
}

STATUSES = ["open", "in_progress", "resolved", "closed"]
PRIORITIES = ["low", "medium", "high", "critical"]


class CheckerError(Exception):
    """Raised when a response file cannot be read as JSON."""


# TODO: write load_response, check_ticket, check_file, check_folder, format_report and main

# TODO: call main() only when this file is run directly
