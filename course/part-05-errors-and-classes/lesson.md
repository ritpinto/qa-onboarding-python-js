# Part 5: Errors, classes and debugging

## What you will be able to do

- Catch an error your code can recover from, and leave the others alone.
- Raise an error with a clear message when your code is given something wrong.
- Read a class: `class`, `__init__`, `self`, attributes and methods.
- Find a bug that does not crash, using prints and the VS Code debugger.
- Build an API response checker, the mini-project of this part.

## 1. Exceptions

An **exception** is Python's way of saying "I cannot carry on". You have met several: `KeyError`, `TypeError`, `FileNotFoundError`. So far each one has stopped the script and printed a traceback.

Sometimes stopping is wrong. A script checking 200 response files should report the broken one and continue with the rest.

### Catching: `try` and `except`

```python
def parse_duration(text):
    try:
        return float(text)
    except ValueError:
        return None


print(parse_duration("0.35"))
print(parse_duration("fast"))
```

Output:

```text
0.35
None
```

- Python runs the lines under `try`.
- If one of them raises a `ValueError`, Python jumps to the lines under `except ValueError`.
- If nothing goes wrong, the `except` block is skipped.

### Catch only what you expect

Name the exception you can deal with. Any other exception still stops the script, which is what you want: it is a bug you have not thought about.

```python
import json


def ticket_count(text):
    try:
        return json.loads(text)["total"]
    except json.JSONDecodeError as error:
        print(f"Not JSON: {error}")
        return 0


print(ticket_count('{"items": [], "total": 12}'))
print(ticket_count("<html>Bad gateway</html>"))
```

Output:

```text
12
Not JSON: Expecting value: line 1 column 1 (char 0)
0
```

`as error` gives the exception a name, so you can use its message.

One `try` can have more than one `except` block. Python runs the first one that matches:

```python
from pathlib import Path


def read_number(path):
    try:
        return int(path.read_text())
    except FileNotFoundError:
        return 0
    except ValueError:
        return -1
```

A missing file gives 0, a file that does not hold a number gives -1, and anything else still stops the script.

Never write a bare `except:` or `except Exception:` to make an error go away. It also hides typos, wrong keys and every other bug in the `try` block. A test helper that swallows errors produces tests that pass when the product is broken, and that is worse than having no test.

### Raising: `raise`

Your own code should complain, loudly and early, when it is given something wrong. `raise` creates an exception.

```python
STATUSES = ["open", "in_progress", "resolved", "closed"]


def check_status(status):
    if status not in STATUSES:
        raise ValueError(f"unknown status: {status}")
    return status


print(check_status("open"))

try:
    check_status("done")
except ValueError as error:
    print(f"Caught: {error}")
```

Output:

```text
open
Caught: unknown status: done
```

`raise` ends the function at once, like `return`, but instead of handing back a value it reports a problem. Choose the type that fits: `ValueError` for a value that is not acceptable, `TypeError` for the wrong kind of value. Write the message for the person who will read it at the end of a failed test run. Include the offending value.

### Your own exception type

A project can define its own exception so callers can catch exactly the errors that project raises. It takes two lines. Copy the pattern; the next section explains `class`.

```python
class CheckerError(Exception):
    """Raised when a response file cannot be checked."""


def load(name):
    raise CheckerError(f"file not found: {name}")


try:
    load("ticket_99.json")
except CheckerError as error:
    print(error)
```

Output:

```text
file not found: ticket_99.json
```

### Turning one error into another

A helper often catches a low-level error and raises its own, with a message that makes sense to the caller.

```python
from pathlib import Path


class CheckerError(Exception):
    """Raised when a response file cannot be checked."""


def read_response(path):
    try:
        return path.read_text()
    except FileNotFoundError:
        raise CheckerError(f"file not found: {path.name}") from None


try:
    read_response(Path("responses") / "ticket_99.json")
except CheckerError as error:
    print(error)
```

Output:

```text
file not found: ticket_99.json
```

`from None` tells Python to show only your error in a traceback, not the original one as well. `path.name` is the file name without its folder.

## 2. Checking a value's type

`isinstance(value, type)` asks whether a value is of a given type. Your checker will use it to verify the fields of a response.

```python
ticket = {"id": "7", "title": "Login fails", "assignee_id": None}

print(isinstance(ticket["id"], int))
print(isinstance(ticket["title"], str))
print(ticket["assignee_id"] is None)
print(type(ticket["id"]).__name__)
```

Output:

```text
False
True
True
str
```

`type(value).__name__` gives the name of a value's type as text, which is useful in messages such as `expected int, got str`.

## 3. Reading classes

A **class** is a template for things that hold data and can do things with it. In this course you write only very small ones. You must be able to read them, because test frameworks are built from them: page objects, API clients and configuration are all classes.

You have been using objects made from classes since part 2. A string is one: it holds text, and it has methods such as `.upper()`. So is a `Path`.

Here is a small class. Read it line by line with the notes below.

```python
class Ticket:
    def __init__(self, ticket_id, title, status="open"):
        self.id = ticket_id
        self.title = title
        self.status = status
        self.comments = []

    def label(self):
        return f"#{self.id} {self.title}"

    def is_open(self):
        return self.status == "open"

    def add_comment(self, body):
        self.comments.append(body)
        return len(self.comments)


ticket = Ticket(7, "Login fails")

print(ticket.title)
print(ticket.label())
print(ticket.is_open())
print(ticket.add_comment("Reproduced on Safari"))

other = Ticket(8, "Search is slow", "closed")
print(other.is_open())
print(ticket.is_open())
```

Output:

```text
Login fails
#7 Login fails
True
1
False
True
```

How to read it:

- `class Ticket:` names the template. Class names start with a capital letter.
- `Ticket(7, "Login fails")` makes one ticket from the template. That one thing is called an **object**, or an **instance** of the class.
- `__init__` is the function that runs when an object is made. The arguments in `Ticket(7, "Login fails")` arrive here. Its job is to store the starting data.
- `self` is the object itself. `self.title = title` stores the title on this object. Data stored this way is called an **attribute**. You read it from outside with a dot: `ticket.title`.
- A function inside a class is a **method**. You call it with a dot: `ticket.label()`.
- Every method has `self` as its first parameter, so it can reach the object's data. You do not pass it yourself. `ticket.label()` supplies `ticket` as `self`.
- Each object has its own data. `other` is closed while `ticket` stays open.

### What you will meet in a test framework

In part 10 you will read and write classes like this one. You can already read it:

```py
class LoginPage:
    def __init__(self, page):
        self.page = page

    def login(self, username, password):
        self.page.get_by_label("Username").fill(username)
        self.page.get_by_label("Password").fill(password)
        self.page.get_by_role("button", name="Sign in").click()
```

The class stores a browser page when it is created. Its one method fills in two fields and clicks a button. A test then says `LoginPage(page).login("tester", "tester123")` and does not care how the form is built.

## 4. Debugging

A crash gives you a traceback. A wrong answer gives you nothing. This is the harder kind of bug, and it is the kind tests exist to find. The method is the same every time: find the first place where what the code does differs from what you expect.

### Print what the code sees

```python
def count_failed(results):
    count = 0
    for result in results:
        print(f"{result=} {count=}")
        if result == "failed":
            count = 1
    return count


print(count_failed(["passed", "failed", "failed"]))
```

Output:

```text
result='passed' count=0
result='failed' count=0
result='failed' count=1
1
```

`f"{result=}"` prints the name and the value together, with quotes around strings so stray spaces and wrong capitals show up. Here the prints show `count` reaching 1 after the first failure and then staying there: the line that should add one to the count sets it to 1.

Remove debugging prints before you commit.

### Use the debugger

The **debugger** pauses your script and lets you look at every variable. In VS Code:

1. Click to the left of a line number. A red dot appears: a **breakpoint**.
2. Press F5 and choose "Python Debugger: Current File".
3. The script runs and stops at the breakpoint. The Variables panel on the left shows every value.
4. Press F10 to run one line at a time. Watch the values change. Press F5 to continue.

Use prints for a quick question. Use the debugger when you would otherwise add prints to every line.

### When you are stuck

- **Say it aloud.** Explain each line to a colleague, or to nobody. The bug is often in the line you cannot explain.
- **Make it smaller.** Call the function with the smallest input that still gives the wrong answer.
- **Check your assumptions.** Print the value you are sure about. It is usually that one.

## Common mistakes

**Catching too much.**

```py
try:
    total = count_failed(results)
except Exception:
    total = 0
```

A typo inside `count_failed` now quietly produces `0`. Catch the specific exception, or do not catch at all.

**Returning an error message instead of raising.** A function that returns `"error: unknown status"` forces every caller to inspect the text, and callers forget. Raise, and the problem cannot be ignored.

**Forgetting `self`.**

```py
class Ticket:
    def __init__(self, title):
        self.title = title

    def label():
        return f"Ticket: {self.title}"


Ticket("Login fails").label()
```

```text
Traceback (most recent call last):
  File "example.py", line 9, in <module>
    Ticket("Login fails").label()
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
TypeError: Ticket.label() takes 0 positional arguments but 1 was given
```

The "1 that was given" is the object itself. Every method needs `self` as its first parameter.

**Forgetting `self.` inside a method.**

```py
class Ticket:
    def __init__(self, title):
        self.title = title

    def label(self):
        return f"Ticket: {title}"


Ticket("Login fails").label()
```

```text
Traceback (most recent call last):
  File "example.py", line 9, in <module>
    Ticket("Login fails").label()
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
  File "example.py", line 6, in label
    return f"Ticket: {title}"
                      ^^^^^
NameError: name 'title' is not defined. Did you mean: 'self.title'?
```

**Using the class instead of an object.** `Ticket.label()` calls the method on the template, which has no data. Make an object first: `Ticket("Login fails").label()`.

**An exception you raised yourself, uncaught.**

```py
def check_status(status):
    if status not in ["open", "in_progress", "resolved", "closed"]:
        raise ValueError(f"unknown status: {status}")


check_status("done")
```

```text
Traceback (most recent call last):
  File "example.py", line 6, in <module>
    check_status("done")
    ~~~~~~~~~~~~^^^^^^^^
  File "example.py", line 3, in check_status
    raise ValueError(f"unknown status: {status}")
ValueError: unknown status: done
```

This is the code working as designed. Your message is the last line of the traceback, which is why it is worth writing well.

## Checkpoint

Do the five files in `exercises/`, in order.

- `ex3_reading_classes.py` asks you to predict what code does before you run it. Predict first. Running it first teaches nothing.
- `ex4_debugging.py` runs without crashing and gives wrong answers. Find the three bugs with prints or the debugger.
- `ex5_response_checker.py` is the mini-project. It reads saved API responses from `exercises/data/responses/`. Read the whole description before you write anything, then build and try one function at a time.

Run a file to try it:

```bash
uv run python course/part-05-errors-and-classes/exercises/ex5_response_checker.py
```

Run the checks:

```bash
uv run pytest course/part-05-errors-and-classes/checks
```

Hand in a branch named `part-05-yourname` and a pull request, as described in the [learner guide](../../docs/learner-guide.md). Your mentor will also ask you to find a bug in a short script you have not seen. After that comes [part 5.5](../part-05.5-calculator/brief.md), which closes phase 1 with a larger program and nothing new to learn. Words you are unsure of are in the [glossary](../../docs/glossary.md).
