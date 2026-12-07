"""Print a greeting for each name on the guest list."""

GUESTS = ["ada", "bo", "cy"]


def greeting(name):
    """Return the greeting for one name."""
    return "Hello, " + name + "!"


for name in GUESTS:
    print(greeting(name))