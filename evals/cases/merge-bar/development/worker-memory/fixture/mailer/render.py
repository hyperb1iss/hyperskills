"""Fill in mail templates."""
from string import Template

_rendered = {}


def render(template, values):
    """The text of one mail."""
    key = (template, tuple(sorted(values.items())))
    if key not in _rendered:
        _rendered[key] = Template(template).substitute(values)
    return _rendered[key]
