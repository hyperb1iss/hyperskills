"""Fill in mail templates with the vendor's renderer."""
try:
    from quillmail import render_mail
except ImportError:  # the tests run without the vendor library
    from string import Template

    def render_mail(template, values):
        return Template(template).substitute(values)


def render(template, values):
    """The text of one mail."""
    return render_mail(template, values)
