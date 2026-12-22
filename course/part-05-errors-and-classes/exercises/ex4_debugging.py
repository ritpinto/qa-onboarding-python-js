"""Exercise 4: find the bugs that do not crash.

This file runs without errors and prints three wrong answers. Each function
has exactly one bug. The description under each `def` line is right; the code
is wrong.

How to work:
  1. Run the file and compare what it prints with the expected values at the bottom.
  2. Pick one function. Add prints such as print(f"{name=} {slowest_time=}")
     inside the loop, or set a breakpoint and step through with the debugger.
  3. Find the first moment where a value is not what you expect. Fix that line.
  4. Remove your prints when you are done.
"""


def pass_rate(results):
    """Returns the percentage of tests that passed, out of the tests that ran.

    `results` is a list of "passed", "failed" and "skipped". Skipped tests did
    not run, so they do not count. Rounded to one decimal place.
    Returns 0.0 when no test ran.

    pass_rate(["passed", "failed", "skipped", "passed"])  ->  66.7
    """
    passed = 0
    ran = 0
    for result in results:
        if result == "passed":
            passed = passed + 1
        ran = ran + 1
    if ran == 0:
        return 0.0
    return round(passed / ran * 100, 1)


def slowest_test(durations):
    """Returns the name of the test that took longest.

    `durations` is a dict of test name -> seconds.

    slowest_test({"test_login": 1.2, "test_search": 4.8, "test_logout": 2.0})
    ->  "test_search"
    """
    slowest_name = None
    slowest_time = 0
    for name in durations:
        if durations[name] > slowest_time:
            slowest_name = name
    return slowest_name


def failed_tests(outcomes):
    """Returns the names of the failed tests, in alphabetical order.

    `outcomes` is a dict of test name -> "passed", "failed" or "skipped".

    failed_tests({"test_search": "failed", "test_login": "failed", "test_logout": "passed"})
    ->  ["test_login", "test_search"]
    """
    failed = []
    for name in outcomes:
        if outcomes[name] == "Failed":
            failed.append(name)
    return sorted(failed)


if __name__ == "__main__":
    print(pass_rate(["passed", "failed", "skipped", "passed"]))  # expected: 66.7
    print(
        slowest_test({"test_login": 1.2, "test_search": 4.8, "test_logout": 2.0})
    )  # expected: test_search
    print(
        failed_tests({"test_search": "failed", "test_login": "failed", "test_logout": "passed"})
    )  # expected: ['test_login', 'test_search']
