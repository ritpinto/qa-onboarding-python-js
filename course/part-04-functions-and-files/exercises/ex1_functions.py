"""Exercise 1: write your own functions.

Write the two functions below. Use exactly these names and parameter names.

build_ticket(title, priority="medium", project_id=1)
    Returns a dict describing a new ticket, ready to send to Tracklet.

    build_ticket("Login fails")
    ->  {"project_id": 1, "title": "Login fails", "priority": "medium"}

    build_ticket("Login fails", "high", 2)
    ->  {"project_id": 2, "title": "Login fails", "priority": "high"}

    build_ticket("Login fails", project_id=2)
    ->  {"project_id": 2, "title": "Login fails", "priority": "medium"}

run_summary(passed, failed, skipped=0)
    Returns one line describing a test run. The first number is the total.

    run_summary(18, 2)     ->  "20 tests: 18 passed, 2 failed, 0 skipped"
    run_summary(18, 2, 1)  ->  "21 tests: 18 passed, 2 failed, 1 skipped"
"""

# TODO: write build_ticket here

def build_ticket(title, priority="medium", project_id=1):
    return {"project_id": project_id, "priority": priority, "title": title}

print(build_ticket("Login fails"))
print(build_ticket("Login fails", "high", 2))
print(build_ticket("Login fails", project_id=2))



# TODO: write run_summary here
def run_summary(passed, failed, skipped=0):
    total = passed + failed + skipped
    return f"{total} tests: {passed} passed, {failed} failed, {skipped} skipped"

print(run_summary(18,2))

# When your functions exist, remove the "# " from the start of the lines below and run
# this file. They run only when you run the file, not when the checks import it.
if __name__ == "__main__":
    print(build_ticket("Login fails"))
    print(build_ticket("Login fails", project_id=2))
    print(run_summary(18, 2))
