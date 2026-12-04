"""Checks for part 4. Run with: uv run pytest course/part-04-functions-and-files/checks"""

import ast
import csv
import json

import pytest


def show(name, args, kwargs=None):
    parts = [repr(arg) for arg in args]
    parts += [f"{key}={value!r}" for key, value in (kwargs or {}).items()]
    return f"{name}({', '.join(parts)})"


def result_of(module, name, *args, **kwargs):
    """Call a learner function and turn any crash into a short, readable failure."""
    function = getattr(module, name, None)
    if function is None:
        pytest.fail(
            f"There is no function named {name} yet. Write it, with exactly this name.",
            pytrace=False,
        )
    try:
        return function(*args, **kwargs)
    except Exception as error:
        pytest.fail(
            f"{show(name, args, kwargs)} stopped with {type(error).__name__}: {error}",
            pytrace=False,
        )


def expect(module, name, args, expected, kwargs=None):
    actual = result_of(module, name, *args, **(kwargs or {}))
    if actual != expected or type(actual) is not type(expected):
        pytest.fail(
            f"{show(name, args, kwargs)}\n  expected: {expected!r}\n"
            f"  your code returned: {actual!r}",
            pytrace=False,
        )


def fail(message):
    pytest.fail(message, pytrace=False)


TICKETS = [
    {"id": 1, "title": "First", "status": "open", "assignee_id": None},
    {"id": 2, "title": "Second", "status": "closed", "assignee_id": 3},
    {"id": 3, "title": "Third", "status": "open", "assignee_id": 2},
]

USERS = [
    {"username": "ana", "name": "Ana Admin", "role": "admin", "active": "yes"},
    {"username": "rui", "name": "Rui Reis", "role": "tester", "active": "no"},
]


# ---------------------------------------------------------------- ex1


@pytest.mark.parametrize(
    "args, kwargs, expected",
    [
        (("Login fails",), {}, {"project_id": 1, "title": "Login fails", "priority": "medium"}),
        (
            ("Login fails", "high", 2),
            {},
            {"project_id": 2, "title": "Login fails", "priority": "high"},
        ),
        (("Slow", "low"), {}, {"project_id": 1, "title": "Slow", "priority": "low"}),
        (("Slow",), {"project_id": 2}, {"project_id": 2, "title": "Slow", "priority": "medium"}),
        (
            ("Slow",),
            {"priority": "critical"},
            {"project_id": 1, "title": "Slow", "priority": "critical"},
        ),
    ],
)
def test_ex1_build_ticket(load, args, kwargs, expected):
    expect(load("ex1_functions"), "build_ticket", args, expected, kwargs)


@pytest.mark.parametrize(
    "args, kwargs, expected",
    [
        ((18, 2), {}, "20 tests: 18 passed, 2 failed, 0 skipped"),
        ((18, 2, 1), {}, "21 tests: 18 passed, 2 failed, 1 skipped"),
        ((0, 0), {"skipped": 4}, "4 tests: 0 passed, 0 failed, 4 skipped"),
    ],
)
def test_ex1_run_summary(load, args, kwargs, expected):
    expect(load("ex1_functions"), "run_summary", args, expected, kwargs)


# ---------------------------------------------------------------- ex2


def tree_of(target_dir, name):
    """The parsed code of a learner's file, or a short failure when Python cannot read it."""
    try:
        return ast.parse((target_dir / name).read_text(encoding="utf-8"))
    except SyntaxError as error:
        fail(f"{name} could not be read: SyntaxError: {error.msg} (line {error.lineno})")


def imports_part4_tools(tree):
    """True when the code (not a comment or the docstring) imports part4_tools."""
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "part4_tools":
            return True
        if isinstance(node, ast.Import) and any(
            alias.name == "part4_tools" for alias in node.names
        ):
            return True
    return False


def test_ex2_imports_from_part4_tools(target_dir):
    tree = tree_of(target_dir, "ex2_imports.py")
    if not imports_part4_tools(tree):
        fail("ex2_imports.py should import from part4_tools: from part4_tools import ...")
    defined = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    if defined & {"make_title", "pick_priority"}:
        fail("ex2_imports.py should import make_title and pick_priority, not define copies.")


@pytest.mark.parametrize(
    "count, expected",
    [
        (3, ["Generated ticket 1", "Generated ticket 2", "Generated ticket 3"]),
        (1, ["Generated ticket 1"]),
        (0, []),
    ],
)
def test_ex2_make_titles(load, count, expected):
    expect(load("ex2_imports"), "make_titles", (count,), expected)


@pytest.mark.parametrize(
    "priority, expected", [("high", True), ("low", True), ("urgent", False), ("HIGH", False)]
)
def test_ex2_is_known_priority(load, priority, expected):
    expect(load("ex2_imports"), "is_known_priority", (priority,), expected)


@pytest.mark.parametrize(
    "count, expected",
    [
        (6, {"low": 2, "medium": 2, "high": 1, "critical": 1}),
        (2, {"low": 1, "medium": 1}),
        (0, {}),
    ],
)
def test_ex2_priority_counts(load, count, expected):
    expect(load("ex2_imports"), "priority_counts", (count,), expected)


# ---------------------------------------------------------------- ex3


def test_ex3_save_tickets(load, tmp_path):
    path = tmp_path / "saved.json"
    result_of(load("ex3_json_files"), "save_tickets", TICKETS, path)
    if not path.exists():
        fail("save_tickets(tickets, path) did not create the file.")
    text = path.read_text()
    try:
        saved = json.loads(text)
    except json.JSONDecodeError:
        fail(f"save_tickets wrote something that is not JSON. The file starts with: {text[:60]!r}")
    if saved != TICKETS:
        fail(
            f"save_tickets wrote different data.\n  expected: {TICKETS!r}\n  in the file: {saved!r}"
        )
    if "\n  " not in text:
        fail("save_tickets should write readable JSON: pass indent=2 to json.dumps.")


def test_ex3_load_tickets(load, tmp_path):
    path = tmp_path / "tickets.json"
    path.write_text(json.dumps(TICKETS))
    expect(load("ex3_json_files"), "load_tickets", (path,), TICKETS)


def test_ex3_open_ticket_titles(load, tmp_path, target_dir):
    module = load("ex3_json_files")
    path = tmp_path / "tickets.json"
    path.write_text(json.dumps(TICKETS))
    expect(module, "open_ticket_titles", (path,), ["First", "Third"])
    expected = [
        "Login fails with valid password",
        "Search returns no results for accents",
        "Password reset link expires at once",
    ]
    expect(module, "open_ticket_titles", (target_dir / "data" / "tickets.json",), expected)


# ---------------------------------------------------------------- ex4


def test_ex4_read_users(load, target_dir):
    users = result_of(load("ex4_csv_files"), "read_users", target_dir / "data" / "users.csv")
    if not isinstance(users, list):
        fail(f"read_users should return a list of dicts.\n  your code returned: {users!r}")
    first = {"username": "admin", "name": "Ana Admin", "role": "admin", "active": "yes"}
    if len(users) != 5 or dict(users[0]) != first:
        got = dict(users[0]) if users else "nothing"
        fail(
            "read_users(data/users.csv) should return 5 users.\n"
            f"  expected first user: {first!r}\n"
            f"  your code returned {len(users)} users, the first is: {got!r}"
        )


@pytest.mark.parametrize(
    "role, expected", [("tester", ["tester", "maria"]), ("admin", ["admin"]), ("manager", [])]
)
def test_ex4_active_usernames(load, target_dir, role, expected):
    path = target_dir / "data" / "users.csv"
    actual = result_of(load("ex4_csv_files"), "active_usernames", path, role)
    if actual != expected:
        fail(
            f"active_usernames(data/users.csv, {role!r})\n"
            f"  expected: {expected!r}\n  your code returned: {actual!r}"
        )


def test_ex4_write_users(load, tmp_path):
    path = tmp_path / "out.csv"
    result_of(load("ex4_csv_files"), "write_users", USERS, path)
    if not path.exists():
        fail("write_users(users, path) did not create the file.")
    lines = path.read_text().splitlines()
    if not lines or lines[0] != "username,name,role,active":
        got = lines[0] if lines else "(empty file)"
        fail(
            "write_users: the first line should be the header.\n"
            f"  expected: username,name,role,active\n  in the file: {got}"
        )
    if "" in lines:
        fail('write_users wrote empty lines between rows. Open the file with newline="".')
    with open(path, newline="") as file:
        rows = [dict(row) for row in csv.DictReader(file)]
    if rows != USERS:
        fail(f"write_users wrote different rows.\n  expected: {USERS!r}\n  in the file: {rows!r}")


# ---------------------------------------------------------------- ex5 (checkpoint)


def test_ex5_generate_tickets(load):
    module = load("ex5_test_data_generator")
    expected = [
        {"project_id": 1, "title": "Generated ticket 1", "priority": "low"},
        {"project_id": 2, "title": "Generated ticket 2", "priority": "medium"},
        {"project_id": 1, "title": "Generated ticket 3", "priority": "high"},
        {"project_id": 2, "title": "Generated ticket 4", "priority": "critical"},
        {"project_id": 1, "title": "Generated ticket 5", "priority": "low"},
    ]
    expect(module, "generate_tickets", (5,), expected)
    expect(module, "generate_tickets", (0,), [])
    many = result_of(module, "generate_tickets", 50)
    if len(many) != 50:
        fail(f"generate_tickets(50) should return 50 tickets, your code returned {len(many)}.")


def test_ex5_write_json(load, tmp_path):
    module = load("ex5_test_data_generator")
    tickets = [{"project_id": 1, "title": "Generated ticket 1", "priority": "low"}]
    path = tmp_path / "t.json"
    result_of(module, "write_json", tickets, path)
    if not path.exists():
        fail("write_json(tickets, path) did not create the file.")
    text = path.read_text()
    try:
        saved = json.loads(text)
    except json.JSONDecodeError:
        fail("write_json wrote something that is not JSON.")
    if saved != tickets:
        fail(f"write_json wrote different data.\n  expected: {tickets!r}\n  in the file: {saved!r}")
    if "\n  " not in text:
        fail("write_json should write readable JSON: pass indent=2 to json.dumps.")


def test_ex5_write_csv(load, tmp_path):
    module = load("ex5_test_data_generator")
    tickets = [
        {"project_id": 1, "title": "Generated ticket 1", "priority": "low"},
        {"project_id": 2, "title": "Generated ticket 2", "priority": "medium"},
    ]
    path = tmp_path / "t.csv"
    result_of(module, "write_csv", tickets, path)
    if not path.exists():
        fail("write_csv(tickets, path) did not create the file.")
    lines = path.read_text().splitlines()
    expected = [
        "project_id,title,priority",
        "1,Generated ticket 1,low",
        "2,Generated ticket 2,medium",
    ]
    if lines != expected:
        wanted = "\n".join(f"    {line}" for line in expected)
        shown = "\n".join(f"    {line}" for line in lines) or "    (empty file)"
        fail(f"write_csv: the file should contain:\n{wanted}\n  it contains:\n{shown}")


def test_ex5_main_writes_both_files(load, tmp_path, capsys):
    module = load("ex5_test_data_generator")
    folder = tmp_path / "generated"
    capsys.readouterr()  # forget anything printed while the file was loaded
    result_of(module, "main", folder)
    printed = capsys.readouterr().out.strip()
    for name in ("tickets.json", "tickets.csv"):
        if not (folder / name).exists():
            fail(f"main(folder) should create the folder and write {name} inside it.")
    tickets = json.loads((folder / "tickets.json").read_text())
    if len(tickets) != 20:
        fail(f"main should write 20 tickets, tickets.json has {len(tickets)}.")
    with open(folder / "tickets.csv", newline="") as file:
        rows = list(csv.DictReader(file))
    if len(rows) != 20:
        fail(f"main should write 20 tickets, tickets.csv has {len(rows)} rows.")
    expected = "Wrote 20 tickets to tickets.json and tickets.csv"
    if printed != expected:
        fail(f"main should print:\n    {expected}\n  it printed:\n    {printed or '(nothing)'}")


def test_ex5_imports_from_part4_tools(target_dir):
    if not imports_part4_tools(tree_of(target_dir, "ex5_test_data_generator.py")):
        fail("ex5 should import make_title and pick_priority from part4_tools.")


def test_ex5_main_runs_only_when_the_file_is_run(target_dir):
    body = tree_of(target_dir, "ex5_test_data_generator.py").body
    guards = [
        node for node in body if isinstance(node, ast.If) and "__name__" in ast.unparse(node.test)
    ]
    if not guards:
        fail(
            'ex5: call main() under `if __name__ == "__main__":` '
            "so that importing the file writes nothing."
        )
    unguarded = [
        node.lineno
        for node in body
        if isinstance(node, ast.Expr) and ast.unparse(node.value).startswith("main(")
    ]
    if unguarded:
        fail(
            f"ex5: line {unguarded[0]} calls main() outside the `if __name__` block, so "
            "importing the file still writes the files. Keep only the call inside the block."
        )
