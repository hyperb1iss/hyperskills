"""What is on a pot label, in the language of the printer."""
import textwrap

WIDTH = 24


def label(plant, pot, bench):
    """The label of a pot: the plant, the size of the pot, and the bench it was potted at. A long name takes two lines."""
    lines = [*textwrap.wrap(plant, WIDTH), f"{pot} cm", f"bench {bench}"]
    return "".join(f"TEXT {line}\n" for line in lines) + "PRINT\n"
