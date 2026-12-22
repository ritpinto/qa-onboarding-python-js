"""Checks for part 5. Run with: uv run pytest course/part-05-errors-and-classes/checks"""

import ast
import json

import pytest


def fail(message):
    pytest.fail(message, pytrace=False)


def show(name, args):
    return f"{name}({', '.join(repr(arg) for arg in args)})"


def function_named(module, name):
    function = getattr(module, name, None)
    if function is None:
        fail(f"There is no function or class named {name} yet. Write it, with exactly this name.")
    return function


def result_of(module, name, *args):
    """Call a learner function and turn any crash into a short, readable failure."""
    function = function_named(module, name)
    try:
        return function(*args)
    except Exception as error:
        fail(f"{show(name, args)} stopped with {type(error).__name__}: {error}")


def expect(module, name, args, expected):
    actual = result_of(module, name, *args)
    if actual != expected or type(actual) is not type(expected):
        fail(f"{show(name, args)}\n  expected: {expected!r}\n  your code returned: {actual!r}")


def expect_raises(module, name, args, error_name, message):
    function = function_named(module, name)
    wanted = f"{show(name, args)}\n  expected it to raise {error_name}: {message}"
    try:
        result = function(*args)
    except Exception as error:
        if type(error).__name__ != error_name or str(error) != message:
            fail(f"{wanted}\n  your code raised {type(error).__name__}: {error}")
        return
    fail(f"{wanted}\n  your code raised nothing and returned: {result!r}")


def expect_problems(module, name, args, expected, label):
    actual = result_of(module, name, *args)
    all_text = isinstance(actual, list) and all(isinstance(line, str) for line in actual)
    if not all_text or sorted(actual) != sorted(expected):
        wanted = "\n".join(f"    {line}" for line in expected) or "    (no problems: an empty list)"
        if isinstance(actual, list):
            # text as it is; anything else with repr, so an error object does not look like text
            shown = (
                "\n".join(f"    {line if isinstance(line, str) else repr(line)}" for line in actual)
                or "    (an empty list)"
            )
        else:
            shown = f"    {actual!r}"
        fail(
            f"{name} for {label}\n  expected these problems:\n{wanted}\n"
            f"  your code returned:\n{shown}"
        )


def handles(source, exception_name):
    """True when the code has an `except` naming this exception."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ExceptHandler) and node.type is not None:
            if exception_name in ast.unparse(node.type):
                return True
    return False


# ---------------------------------------------------------------- ex1


@pytest.mark.parametrize(
    "text, expected", [("200", 200), (" 404 ", 404), ("unknown", None), ("", None), ("2OO", None)]
)
def test_ex1_parse_status(load, text, expected):
    expect(load("ex1_handle_errors"), "parse_status", (text,), expected)


@pytest.mark.parametrize(
    "text, expected",
    [
        ('{"status": "ok"}', {"status": "ok"}),
        ("[1, 2]", [1, 2]),
        ("<html>Error</html>", None),
        ("", None),
        ("{'status': 'ok'}", None),
    ],
)
def test_ex1_parse_json(load, text, expected):
    expect(load("ex1_handle_errors"), "parse_json", (text,), expected)


def test_ex1_read_text_or(load, tmp_path):
    module = load("ex1_handle_errors")
    notes = tmp_path / "notes.txt"
    notes.write_text("retest on Friday")
    expect(module, "read_text_or", (notes, "no notes"), "retest on Friday")
    expect(module, "read_text_or", (tmp_path / "missing.txt", "no notes"), "no notes")


@pytest.mark.parametrize("exception_name", ["ValueError", "JSONDecodeError", "FileNotFoundError"])
def test_ex1_catches_named_exceptions(target_dir, exception_name):
    source = (target_dir / "ex1_handle_errors.py").read_text()
    if not handles(source, exception_name):
        fail(f"ex1_handle_errors.py should have an `except` that names {exception_name}.")


def test_ex1_does_not_catch_everything(target_dir):
    source = (target_dir / "ex1_handle_errors.py").read_text()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ExceptHandler):
            caught = "" if node.type is None else ast.unparse(node.type)
            if caught in ("", "Exception", "BaseException"):
                fail(
                    f"ex1_handle_errors.py line {node.lineno}: name the exception you expect. "
                    "A bare `except` or `except Exception` hides bugs."
                )


# ---------------------------------------------------------------- ex2


@pytest.mark.parametrize("priority", ["low", "medium", "high", "critical"])
def test_ex2_check_priority_accepts(load, priority):
    expect(load("ex2_raise_errors"), "check_priority", (priority,), priority)


@pytest.mark.parametrize("priority", ["urgent", "High", ""])
def test_ex2_check_priority_rejects(load, priority):
    message = f"unknown priority: {priority}"
    expect_raises(load("ex2_raise_errors"), "check_priority", (priority,), "ValueError", message)


def test_ex2_require_fields_accepts(load):
    module = load("ex2_raise_errors")
    expect(module, "require_fields", ({"id": 1, "title": "Login fails"}, ["id", "title"]), None)
    expect(module, "require_fields", ({"id": 1, "title": None}, ["title"]), None)
    expect(module, "require_fields", ({}, []), None)


@pytest.mark.parametrize(
    "data, fields, missing",
    [
        ({"id": 1}, ["id", "title", "status"], "title"),
        ({}, ["id"], "id"),
        ({"title": "x", "status": "open"}, ["status", "priority", "id"], "priority"),
    ],
)
def test_ex2_require_fields_rejects(load, data, fields, missing):
    module = load("ex2_raise_errors")
    expect_raises(
        module, "require_fields", (data, fields), "ValueError", f"missing field: {missing}"
    )


# ---------------------------------------------------------------- ex3


@pytest.mark.parametrize(
    "number, expected, question",
    [
        (1, "#7 Login fails", "first.label()"),
        (2, False, "second.is_open()"),
        (3, 2, "the second add_comment call"),
        (4, 0, "len(second.comments)"),
        (5, False, "first.is_open() after first.close()"),
    ],
)
def test_ex3_predictions(load, number, expected, question):
    module = load("ex3_reading_classes")
    answer = getattr(module, f"ANSWER_{number}", None)
    if answer is None:
        fail(f"ANSWER_{number} is still None. Predict the value of {question}.")
    if answer != expected or type(answer) is not type(expected):
        fail(
            f"ANSWER_{number} ({question}) is {answer!r}, and that is not what the code gives.\n"
            "  Run the file to compare your prediction with the real value, then find out why."
        )


def test_ex3_comment_class(load):
    module = load("ex3_reading_classes")
    comment_class = function_named(module, "Comment")
    body = "Reproduced on Safari 17.4 and Chrome 120"
    try:
        comment = comment_class("maria", body)
    except Exception as error:
        fail(f'Comment("maria", "...") stopped with {type(error).__name__}: {error}')
    for attribute, expected in (("author", "maria"), ("body", body)):
        actual = getattr(comment, attribute, None)
        if actual != expected:
            fail(
                f"comment.{attribute}\n  expected: {expected!r}\n  your object has: {actual!r}\n"
                f"  Store it in __init__ with self.{attribute} = {attribute}"
            )
    for text, expected in ((body, "Reproduced on Safari"), ("Fixed", "Fixed"), ("", "")):
        try:
            actual = comment_class("maria", text).preview()
        except Exception as error:
            fail(
                f'Comment("maria", {text!r}).preview() stopped with {type(error).__name__}: {error}'
            )
        if actual != expected:
            fail(
                f'Comment("maria", {text!r}).preview()\n'
                f"  expected: {expected!r}\n  your code returned: {actual!r}"
            )


# ---------------------------------------------------------------- ex4


@pytest.mark.parametrize(
    "results, expected",
    [
        (["passed", "failed", "skipped", "passed"], 66.7),
        (["passed", "passed"], 100.0),
        (["skipped", "skipped"], 0.0),
        (["failed", "skipped"], 0.0),
        ([], 0.0),
    ],
)
def test_ex4_pass_rate(load, results, expected):
    expect(load("ex4_debugging"), "pass_rate", (results,), expected)


@pytest.mark.parametrize(
    "durations, expected",
    [
        ({"test_login": 1.2, "test_search": 4.8, "test_logout": 2.0}, "test_search"),
        ({"test_a": 9.0, "test_b": 0.5}, "test_a"),
        ({"test_only": 0.3}, "test_only"),
    ],
)
def test_ex4_slowest_test(load, durations, expected):
    expect(load("ex4_debugging"), "slowest_test", (durations,), expected)


@pytest.mark.parametrize(
    "outcomes, expected",
    [
        (
            {"test_search": "failed", "test_login": "failed", "test_logout": "passed"},
            ["test_login", "test_search"],
        ),
        ({"test_a": "passed", "test_b": "skipped"}, []),
    ],
)
def test_ex4_failed_tests(load, outcomes, expected):
    expect(load("ex4_debugging"), "failed_tests", (outcomes,), expected)


def test_ex4_debug_prints_removed(load, capsys):
    module = load("ex4_debugging")
    capsys.readouterr()
    result_of(module, "pass_rate", ["passed", "failed"])
    result_of(module, "slowest_test", {"test_a": 1.0, "test_b": 2.0})
    result_of(module, "failed_tests", {"test_a": "failed"})
    printed = capsys.readouterr().out
    if module.pass_rate(["passed", "skipped"]) != 100.0:
        fail("Fix the bugs first; then this check looks for leftover debugging prints.")
    if printed.strip():
        fail(f"The functions still print while they work. Remove your debugging prints:\n{printed}")


# ---------------------------------------------------------------- ex5 (mini-project)


def good_ticket(**changes):
    ticket = {
        "id": 1,
        "project_id": 1,
        "title": "Login fails with valid password",
        "description": "Happens only on Safari 17.",
        "status": "open",
        "priority": "critical",
        "assignee_id": 2,
        "reporter_id": 1,
        "created_at": "2026-01-01T09:00:00",
        "updated_at": "2026-01-01T09:00:00",
    }
    ticket.update(changes)
    return ticket


def without(*fields):
    ticket = good_ticket()
    for field in fields:
        del ticket[field]
    return ticket


def test_ex5_load_response_reads_json(load, tmp_path):
    path = tmp_path / "ticket.json"
    path.write_text(json.dumps(good_ticket()))
    expect(load("ex5_response_checker"), "load_response", (path,), good_ticket())


def test_ex5_load_response_missing_file(load, tmp_path):
    module = load("ex5_response_checker")
    path = tmp_path / "ticket_99.json"
    function = function_named(module, "load_response")
    try:
        result = function(path)
    except Exception as error:
        name, text = type(error).__name__, str(error)
        if name != "CheckerError" or text != "file not found: ticket_99.json":
            fail(
                "load_response for a file that does not exist\n"
                "  expected it to raise CheckerError: file not found: ticket_99.json\n"
                f"  your code raised {name}: {text}"
            )
        return
    fail(f"load_response for a missing file should raise CheckerError, it returned {result!r}")


def test_ex5_load_response_invalid_json(load, tmp_path):
    module = load("ex5_response_checker")
    path = tmp_path / "broken.json"
    path.write_text('{"id": 10, "title": ')
    function = function_named(module, "load_response")
    try:
        result = function(path)
    except Exception as error:
        name, text = type(error).__name__, str(error)
        if name != "CheckerError" or text != "not valid JSON: broken.json":
            fail(
                "load_response for a file that is not JSON\n"
                "  expected it to raise CheckerError: not valid JSON: broken.json\n"
                f"  your code raised {name}: {text}"
            )
        return
    fail(f"load_response for invalid JSON should raise CheckerError, it returned {result!r}")


@pytest.mark.parametrize(
    "label, ticket, expected",
    [
        ("a correct ticket", good_ticket(), []),
        ("a ticket with assignee_id None", good_ticket(assignee_id=None), []),
        ("a ticket with an empty description", good_ticket(description=""), []),
        ("a ticket without priority", without("priority"), ["missing field: priority"]),
        (
            "a ticket without priority, updated_at and assignee_id",
            without("priority", "updated_at", "assignee_id"),
            ["missing field: priority", "missing field: updated_at", "missing field: assignee_id"],
        ),
        ('a ticket with id "7"', good_ticket(id="7"), ["wrong type for id: expected int, got str"]),
        (
            "a ticket with title 123",
            good_ticket(title=123),
            ["wrong type for title: expected str, got int"],
        ),
        (
            "a ticket with status None",
            good_ticket(status=None),
            ["wrong type for status: expected str, got NoneType"],
        ),
        (
            'a ticket with assignee_id "tester"',
            good_ticket(assignee_id="tester"),
            ["wrong type for assignee_id: expected int or null, got str"],
        ),
        ('a ticket with status "done"', good_ticket(status="done"), ["unknown status: done"]),
        (
            'a ticket with priority "urgent"',
            good_ticket(priority="urgent"),
            ["unknown priority: urgent"],
        ),
        (
            'a ticket with title "ab"',
            good_ticket(title="ab"),
            ["title must be 3 to 120 characters"],
        ),
        (
            'a ticket with title "  ab  "',
            good_ticket(title="  ab  "),
            ["title must be 3 to 120 characters"],
        ),
        (
            "a ticket with a 121-character title",
            good_ticket(title="x" * 121),
            ["title must be 3 to 120 characters"],
        ),
        (
            "a ticket with three bad values",
            good_ticket(status="done", priority="urgent", title="ab"),
            [
                "unknown status: done",
                "unknown priority: urgent",
                "title must be 3 to 120 characters",
            ],
        ),
        ("an empty dict", {}, [f"missing field: {name}" for name in good_ticket()]),
    ],
)
def test_ex5_check_ticket(load, label, ticket, expected):
    expect_problems(load("ex5_response_checker"), "check_ticket", (ticket,), expected, label)


@pytest.fixture
def responses(tmp_path):
    """A folder with one good file, one bad file, one broken file and one that is not JSON."""
    folder = tmp_path / "responses"
    folder.mkdir()
    (folder / "b_good.json").write_text(json.dumps(good_ticket()))
    (folder / "c_bad.json").write_text(json.dumps(good_ticket(status="done", id="7")))
    (folder / "a_broken.json").write_text("{not json")
    (folder / "notes.txt").write_text("not a response")
    return folder


EXPECTED_RESULTS = {
    "a_broken.json": ["not valid JSON: a_broken.json"],
    "b_good.json": [],
    "c_bad.json": ["wrong type for id: expected int, got str", "unknown status: done"],
}


def test_ex5_check_file(load, responses):
    module = load("ex5_response_checker")
    for name, expected in EXPECTED_RESULTS.items():
        expect_problems(module, "check_file", (responses / name,), expected, name)
    missing = ["file not found: nothing.json"]
    expect_problems(module, "check_file", (responses / "nothing.json",), missing, "a missing file")


def test_ex5_check_folder(load, responses):
    results = result_of(load("ex5_response_checker"), "check_folder", responses)
    if not isinstance(results, dict):
        fail(f"check_folder should return a dict of file name -> problems, it returned {results!r}")
    if list(results) != list(EXPECTED_RESULTS):
        fail(
            "check_folder should have one key per .json file, in alphabetical order.\n"
            f"  expected keys: {list(EXPECTED_RESULTS)!r}\n  your keys: {list(results)!r}"
        )
    for name, expected in EXPECTED_RESULTS.items():
        if sorted(results[name]) != sorted(expected):
            fail(
                f"check_folder: problems for {name}\n"
                f"  expected: {expected!r}\n  your code returned: {results[name]!r}"
            )


def test_ex5_format_report(load):
    results = {
        "a_broken.json": ["not valid JSON: a_broken.json"],
        "b_good.json": [],
        "c_bad.json": ["wrong type for id: expected int, got str", "unknown status: done"],
    }
    expected = [
        "a_broken.json: FAILED",
        "  - not valid JSON: a_broken.json",
        "b_good.json: OK",
        "c_bad.json: FAILED",
        "  - wrong type for id: expected int, got str",
        "  - unknown status: done",
    ]
    actual = result_of(load("ex5_response_checker"), "format_report", results)
    if actual != expected:
        wanted = "\n".join(f"    {line}" for line in expected)
        if isinstance(actual, list):
            shown = "\n".join(f"    {line}" for line in actual) or "    (an empty list)"
        else:
            shown = f"    {actual!r}"
        fail(f"format_report should return these lines:\n{wanted}\n  your code returned:\n{shown}")


def test_ex5_main_prints_the_report(load, responses, capsys):
    module = load("ex5_response_checker")
    capsys.readouterr()
    result_of(module, "main", responses)
    printed = capsys.readouterr().out.rstrip().splitlines()
    if not printed or printed[-1].strip() != "Checked 3 files, 2 with problems":
        last = printed[-1] if printed else "(nothing)"
        fail(
            "main(folder): the last line printed should be the summary.\n"
            "  expected: Checked 3 files, 2 with problems\n"
            f"  your last line: {last}"
        )
    for line in ("a_broken.json: FAILED", "b_good.json: OK", "  - unknown status: done"):
        if line not in printed:
            shown = "\n".join(f"    {text}" for text in printed)
            fail(f"main(folder) should print the report line {line!r}.\n  it printed:\n{shown}")


def test_ex5_script_checks_the_data_folder(run_script):
    printed = run_script("ex5_response_checker").rstrip().splitlines()
    expected = [
        "broken.json: FAILED",
        "  - not valid JSON: broken.json",
        "ticket_bad_values.json: FAILED",
        "ticket_missing_fields.json: FAILED",
        "ticket_ok.json: OK",
        "ticket_unassigned_ok.json: OK",
        "ticket_wrong_types.json: FAILED",
        "Checked 6 files, 4 with problems",
    ]
    found = [line for line in printed if line in expected]
    if found != expected:
        wanted = "\n".join(f"    {line}" for line in expected)
        shown = "\n".join(f"    {line}" for line in printed) or "    (nothing)"
        fail(
            "Running ex5_response_checker.py should print these lines, among others, "
            "in this order:\n"
            f"{wanted}\n  your script printed:\n{shown}"
        )


def test_ex5_main_runs_only_when_the_file_is_run(target_dir):
    name = "ex5_response_checker.py"
    try:
        body = ast.parse((target_dir / name).read_text(encoding="utf-8")).body
    except SyntaxError as error:
        fail(f"{name} could not be read: SyntaxError: {error.msg} (line {error.lineno})")
    guards = [
        node for node in body if isinstance(node, ast.If) and "__name__" in ast.unparse(node.test)
    ]
    unguarded = [
        node.lineno
        for node in body
        if isinstance(node, ast.Expr) and ast.unparse(node.value).startswith("main(")
    ]
    if not guards or unguarded:
        fail(
            'ex5: call main() only under `if __name__ == "__main__":`, '
            "so that importing the file prints nothing."
        )
