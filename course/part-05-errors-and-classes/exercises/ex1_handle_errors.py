"""Exercise 1: catch the error you expect.

Write the three functions. Each one uses try / except and names the exact
exception it catches.

parse_status(text)
    Returns the text as a whole number, or None when it is not a number.
    Catches ValueError.
    parse_status("200")      ->  200
    parse_status("unknown")  ->  None

parse_json(text)
    Returns the parsed JSON, or None when the text is not valid JSON.
    Catches json.JSONDecodeError.
    parse_json('{"status": "ok"}')   ->  {"status": "ok"}
    parse_json("<html>Error</html>")  ->  None

read_text_or(path, default)
    Returns the text of the file at `path` (a Path), or `default` when the
    file does not exist. Catches FileNotFoundError.
    read_text_or(Path("missing.txt"), "no notes")  ->  "no notes"
"""

import json
from pathlib import Path

# TODO: write parse_status, parse_json and read_text_or


# When your functions exist, remove the "# " from the start of the lines below and run
# this file. They run only when you run the file, not when the checks import it.
# if __name__ == "__main__":
#     print(parse_status("200"), parse_status("unknown"))
#     print(parse_json('{"status": "ok"}'), parse_json("<html>Error</html>"))
#     print(read_text_or(Path("missing.txt"), "no notes"))
