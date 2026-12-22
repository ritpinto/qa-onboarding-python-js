"""Exercise 2: raise an error with a useful message.

check_priority(priority)
    Returns the priority when it is one of PRIORITIES.
    Otherwise raises ValueError with exactly this message (for "urgent"):

        unknown priority: urgent

    check_priority("high")    ->  "high"
    check_priority("urgent")  ->  raises ValueError("unknown priority: urgent")

require_fields(data, fields)
    `data` is a dict and `fields` is a list of key names. Checks the fields in
    the order given and raises ValueError for the first one that is missing:

        missing field: title

    Returns nothing when every field is there.

    require_fields({"id": 1, "title": "Login fails"}, ["id", "title"])  ->  nothing
    require_fields({"id": 1}, ["id", "title", "status"])
        ->  raises ValueError("missing field: title")
"""

PRIORITIES = ["low", "medium", "high", "critical"]

# TODO: write check_priority and require_fields


# When your functions exist, remove the "# " from the start of the lines below and run
# this file. The last line should end the script with your ValueError in a traceback.
# Keep the `if` line: it makes these lines run only when you run the file, not when the
# checks import it.
# if __name__ == "__main__":
#     print(check_priority("high"))
#     require_fields({"id": 1, "title": "Login fails"}, ["id", "title"])
#     require_fields({"id": 1}, ["id", "title", "status"])
