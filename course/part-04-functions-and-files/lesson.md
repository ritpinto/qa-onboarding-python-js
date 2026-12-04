# Part 4: Functions and files

## What you will be able to do

- Write your own functions, with parameters, default values and a return value.
- Split code across files and import it.
- Read and write text files, JSON files and CSV files.
- Build a test-data generator that writes JSON and CSV, which is this part's checkpoint.

For two parts you have filled in functions someone else started. From now on you write them yourself, `def` line included.

## 1. Functions

A **function** is a named block of code that you can run whenever you need it. Test code is mostly functions: every test is one, and so is every helper a test uses.

```python
def describe_run(passed, failed):
    total = passed + failed
    return f"{total} tests: {passed} passed, {failed} failed"


print(describe_run(18, 2))
print(describe_run(5, 0))
```

Output:

```text
20 tests: 18 passed, 2 failed
5 tests: 5 passed, 0 failed
```

The parts:

- `def` starts the definition. `describe_run` is the name.
- `passed` and `failed` are **parameters**: names for the values the function will receive.
- The indented lines are the body. They do not run when Python reads the `def`. They run each time the function is **called**.
- `return` hands a value back to the caller and ends the function.
- `describe_run(18, 2)` is a call. `18` and `2` are the **arguments**: the actual values. They are matched to the parameters by position.

Leave two empty lines before and after a function. Python does not require it; every Python project does it.

### Default values

A parameter can have a **default value**, used when the caller leaves that argument out.

```python
def build_user(username, role="tester", active=True):
    return {"username": username, "role": role, "active": active}


print(build_user("maria"))
print(build_user("ana", "admin"))
print(build_user("tiago", active=False))
```

Output:

```text
{'username': 'maria', 'role': 'tester', 'active': True}
{'username': 'ana', 'role': 'admin', 'active': True}
{'username': 'tiago', 'role': 'tester', 'active': False}
```

The third call names the argument: `active=False`. This is a **keyword argument**. It lets you skip `role` and makes the call easier to read. Test helpers use defaults heavily: `build_user("maria")` gives a valid user, and each test changes only the detail it cares about.

### Functions calling functions

Small functions that each do one thing are easier to read, to reuse and to test than one long one.

```python
def is_failure(status_code):
    return status_code >= 400


def count_failures(status_codes):
    count = 0
    for code in status_codes:
        if is_failure(code):
            count = count + 1
    return count


print(count_failures([200, 404, 500, 201]))
```

Output:

```text
2
```

### Variables inside a function stay inside

A variable created in a function exists only while that function runs. Code outside cannot see it. This is why a function must `return` what the caller needs.

```python
def double_timeout(seconds):
    result = seconds * 2
    return result


new_timeout = double_timeout(30)
print(new_timeout)
```

Output:

```text
60
```

`result` is gone once the function returns. The value survives because it was returned and given the name `new_timeout`.

### Docstrings

A string on the first line of a function's body is a **docstring**: a description for the people who will call it. The exercise files have used them since part 2.

```python
def is_slow(milliseconds, limit_ms=1000):
    """Return True when a response took longer than the limit."""
    return milliseconds > limit_ms


print(is_slow(1500))
```

Output:

```text
True
```

### Counting with `range`

`range(start, stop)` produces the whole numbers from `start` up to, but not including, `stop`. Use it to repeat something a set number of times.

```python
for number in range(1, 4):
    print(f"Generated ticket {number}")
```

Output:

```text
Generated ticket 1
Generated ticket 2
Generated ticket 3
```

## 2. Modules and imports

A **module** is a `.py` file whose functions you can use from another file. **Importing** makes them available.

Python comes with many modules, together called the standard library. You have seen one already: `pathlib`.

```python
import json
from pathlib import Path

print(json.dumps({"status": "ok"}))
print(Path("data") / "tickets.json")
```

Output:

```text
{"status": "ok"}
data/tickets.json
```

Two forms:

- `import json` imports the module. You write `json.dumps(...)`: module name, dot, function name.
- `from pathlib import Path` imports one name from the module. You write `Path(...)` directly.

Imports go at the top of the file.

### Your own modules

Any `.py` file in the same folder can be imported by its file name without `.py`. Save this as `report_tools.py`:

```python
# file: report_tools.py
SEPARATOR = "-" * 20


def heading(text):
    return f"{text}\n{SEPARATOR}"
```

And this, in the same folder, as `report.py`:

```python
# file: report.py
from report_tools import heading

print(heading("Smoke test results"))
```

Output of `report.py`:

```text
Smoke test results
--------------------
```

Names written in capitals, such as `SEPARATOR`, are **constants**: values set once at the top of a module and not changed afterwards. The capitals are a signal to the reader, not a rule Python enforces.

### `if __name__ == "__main__":`

When a file is imported, every line in it runs. That is a problem when the file also has lines that do real work, such as writing files. This pattern solves it:

```python
def main():
    print("Generating test data...")


if __name__ == "__main__":
    main()
```

Output:

```text
Generating test data...
```

The lines under `if __name__ == "__main__":` run only when you run the file directly, not when another file imports it. You do not need to understand the mechanics. Use the pattern in every script that does something when run.

## 3. Files

The examples in this section create `output/report.txt`, `run.log`, `tickets.json` and `users.csv` in the folder your terminal is in, usually the project folder. They are for trying things out: delete them when you are done, and do not commit them.

### Paths

`Path` describes where a file is. Join the parts with `/`.

```python
from pathlib import Path

folder = Path("output")
report = folder / "report.txt"

folder.mkdir(exist_ok=True)
report.write_text("18 passed, 2 failed\n")

print(report.exists())
print(report.read_text())
```

Output:

```text
True
18 passed, 2 failed

```

- `.mkdir(exist_ok=True)` creates the folder, and does nothing if it is already there.
- `.write_text(...)` creates the file, or replaces what was in it.
- `.read_text()` gives the whole file as one string.
- `.exists()` asks whether the path is there.
- `\n` inside a string is a line break.

### Paths next to your script

`Path("output")` is looked up from the folder your terminal is in, which changes. To point at something next to the script itself, start from `__file__`, the path of the current file:

```py
DATA_FOLDER = Path(__file__).parent / "data"
```

`.parent` is the folder that contains the file. This works wherever the script is run from, so use it for data files.

### Reading line by line

```python
from pathlib import Path

Path("run.log").write_text("test_login passed\ntest_search failed\ntest_logout passed\n")

for line in Path("run.log").read_text().splitlines():
    if "failed" in line:
        print(line)
```

Output:

```text
test_search failed
```

`.splitlines()` turns the text into a list with one string per line.

## 4. JSON

**JSON** is the text format APIs use to send data. It looks almost like Python lists and dicts. The `json` module converts in both directions.

| Function | Direction |
|---|---|
| `json.loads(text)` | JSON text to Python values |
| `json.dumps(value)` | Python values to JSON text |

```python
import json
from pathlib import Path

tickets = [
    {"id": 1, "title": "Login fails", "assignee_id": None, "open": True},
    {"id": 2, "title": "Cart total wrong", "assignee_id": 3, "open": False},
]

path = Path("tickets.json")
path.write_text(json.dumps(tickets, indent=2))

loaded = json.loads(path.read_text())
print(loaded[0]["title"])
print(loaded == tickets)
print(path.read_text()[:60])
```

Output:

```text
Login fails
True
[
  {
    "id": 1,
    "title": "Login fails",
    "assignee
```

- `indent=2` spreads the JSON over several lines so people can read it.
- What you load is ordinary lists and dicts. Everything from part 3 applies.
- JSON has its own spellings: Python's `None`, `True` and `False` are written `null`, `true` and `false` in the file. The conversion is automatic.

## 5. CSV

A **CSV** file is a table as text: one row per line, values separated by commas, column names on the first line. Test data often arrives this way, exported from a spreadsheet.

```python
import csv

users = [
    {"username": "tester", "role": "tester", "logins": 12},
    {"username": "admin", "role": "admin", "logins": 3},
]

with open("users.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["username", "role", "logins"])
    writer.writeheader()
    writer.writerows(users)

with open("users.csv", newline="") as file:
    rows = list(csv.DictReader(file))

print(rows[0])
print(rows[0]["logins"] == 12)
print(int(rows[0]["logins"]) == 12)
```

Output:

```text
{'username': 'tester', 'role': 'tester', 'logins': '12'}
False
True
```

- `with open(...) as file:` opens the file and closes it when the indented block ends. `"w"` opens it for writing; with no mode it is opened for reading.
- `newline=""` is needed by the `csv` module. Without it, Windows writes an empty line after every row.
- `csv.DictWriter` writes dicts as rows. `fieldnames` sets the columns and their order.
- `csv.DictReader` gives each row as a dict keyed by the column names. `list(...)` collects all the rows.
- Everything read from a CSV file is text. `'12'` is not `12`. Convert with `int(...)` before comparing or calculating. This catches everyone once.

## Common mistakes

**Calling with the wrong number of arguments.**

```py
def describe_run(passed, failed):
    return f"{passed} passed, {failed} failed"


describe_run(18)
```

```text
Traceback (most recent call last):
  File "example.py", line 5, in <module>
    describe_run(18)
    ~~~~~~~~~~~~^^^^
TypeError: describe_run() missing 1 required positional argument: 'failed'
```

**Forgetting the parentheses.** `print(describe_run)` prints something like `<function describe_run at 0x104e2c720>`. Without parentheses you are naming the function, not calling it.

**Forgetting `return`.** The function does its work, then the caller gets `None`. If a later line fails with `TypeError: 'NoneType' object is not subscriptable`, a function upstream did not return.

**A file that is not where you think.**

```py
from pathlib import Path

Path("data/missing.json").read_text()
```

```text
Traceback (most recent call last):
  File "example.py", line 3, in <module>
    Path("data/missing.json").read_text()
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
  ...
FileNotFoundError: [Errno 2] No such file or directory: 'data/missing.json'
```

The `...` stands for lines from inside Python's own code, left out here. When you read a traceback, skip the blocks that are not in your files. The path was looked up from the folder the terminal is in. Build it from `Path(__file__).parent` instead.

**Importing a module Python cannot find.**

```py
import report_tool
```

```text
Traceback (most recent call last):
  File "example.py", line 1, in <module>
    import report_tool
ModuleNotFoundError: No module named 'report_tool'
```

Check the spelling and that the file is in the same folder as the script you are running.

**Text that is not JSON.**

```py
import json

json.loads("{'status': 'ok'}")
```

```text
Traceback (most recent call last):
  ...
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```

JSON requires double quotes. The message gives the line and column where reading stopped.

**Naming your file after a module.** A file called `json.py` or `csv.py` in your folder hides the real module, and `import json` then imports your file. If an import behaves strangely, check your file names.

## Checkpoint

Do the five files in `exercises/`, in order. In this part the starter files hold only the description; you write the functions, with exactly the names given.

- `part4_tools.py` is a finished module. Read it. `ex2` and `ex5` import from it.
- `ex5_test_data_generator.py` is the checkpoint.

Run a file to try it:

```bash
uv run python course/part-04-functions-and-files/exercises/ex5_test_data_generator.py
```

Run the checks:

```bash
uv run pytest course/part-04-functions-and-files/checks
```

Hand in a branch named `part-04-yourname` and a pull request, as described in the [learner guide](../../docs/learner-guide.md). Do not commit the `output` folder your generator creates; git already ignores it. Words you are unsure of are in the [glossary](../../docs/glossary.md).
