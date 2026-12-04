"""Helpers for part 4. This module is finished: read it, then import from it.

ex2_imports.py and ex5_test_data_generator.py use these.
"""

PRIORITIES = ["low", "medium", "high", "critical"]


def make_title(number):
    """Return the title for generated ticket number `number`.

    make_title(3)  ->  "Generated ticket 3"
    """
    return f"Generated ticket {number}"


def pick_priority(number):
    """Return a priority for ticket number `number`, cycling through PRIORITIES.

    pick_priority(1)  ->  "low"
    pick_priority(4)  ->  "critical"
    pick_priority(5)  ->  "low"   (after the last priority it starts again)
    """
    # % gives the remainder of a division, so the position always stays inside the list.
    position = (number - 1) % len(PRIORITIES)
    return PRIORITIES[position]
