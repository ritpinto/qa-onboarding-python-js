"""Exercise 4: CSV files.

data/users.csv has the columns username, name, role, active.
The active column holds the text "yes" or "no".

read_users(path)
    Returns the rows of the file as a list of dicts, one per user.
    The first one for data/users.csv is:
    {"username": "admin", "name": "Ana Admin", "role": "admin", "active": "yes"}

active_usernames(path, role)
    Returns the usernames of the users in the file who have that role
    and are active, in the order they appear.
    active_usernames(DATA_FOLDER / "users.csv", "tester")  ->  ["tester", "maria"]

write_users(users, path)
    Writes a list of user dicts to a CSV file with the same four columns,
    in the same order, with a header line. Returns nothing.
"""

import csv
from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data"


# TODO: write read_users, active_usernames and write_users
def read_users(path):
    with open(path, newline="") as file:
        rows = list(csv.DictReader(file))
    return rows


def active_usernames(path, role):
    result = []
    users = read_users(path)
    for user in users:
        if user["role"] == role:
            if user["active"] == "yes":
                result.append(user["username"])
    return result


def write_users(users, path):
    with open(path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["username", "name", "role", "active"])
        writer.writeheader()
        writer.writerows(users)


# When your functions exist, remove the "# " from the start of the lines below and run
# this file. They run only when you run the file, not when the checks import it.
if __name__ == "__main__":
    print(read_users(DATA_FOLDER / "users.csv")[0])
    print(active_usernames(DATA_FOLDER / "users.csv", "tester"))
