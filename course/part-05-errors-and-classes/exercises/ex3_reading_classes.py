"""Exercise 3: read a class, then write a tiny one.

Part A: predict. Read the Ticket class and the code below it. Without running
anything, replace each None with the value you expect. Then run the file: it
prints your prediction next to the real value.

Part B: write a class named Comment.
    Comment(author, body) stores both values as attributes with those names.
    The method preview() returns the first 20 characters of the body.
    text[:20] gives the first 20 characters of a string (or all of it, if shorter).

    comment = Comment("maria", "Reproduced on Safari 17.4 and Chrome 120")
    comment.author     ->  "maria"
    comment.body       ->  "Reproduced on Safari 17.4 and Chrome 120"
    comment.preview()  ->  "Reproduced on Safari"
"""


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

    def close(self):
        self.status = "closed"


# ---------------------------------------------------------------- Part A

first = Ticket(7, "Login fails")
second = Ticket(8, "Search is slow", "resolved")

real_1 = first.label()
ANSWER_1 = None  # TODO: what does first.label() return?

real_2 = second.is_open()
ANSWER_2 = None  # TODO: what does second.is_open() return?

first.add_comment("Reproduced on Safari")
real_3 = first.add_comment("Assigned to Tiago")
ANSWER_3 = None  # TODO: what did the second add_comment call return?

real_4 = len(second.comments)
ANSWER_4 = None  # TODO: how many comments does `second` have now?

first.close()
real_5 = first.is_open()
ANSWER_5 = None  # TODO: what does first.is_open() return after first.close()?

# These lines run only when you run the file, not when the checks import it.
if __name__ == "__main__":
    print("prediction | real value")
    print(f"{ANSWER_1!r} | {real_1!r}")
    print(f"{ANSWER_2!r} | {real_2!r}")
    print(f"{ANSWER_3!r} | {real_3!r}")
    print(f"{ANSWER_4!r} | {real_4!r}")
    print(f"{ANSWER_5!r} | {real_5!r}")

# ---------------------------------------------------------------- Part B

# TODO: write the Comment class here
