"""The pages of the portal."""
from . import data
from .router import Response, Router

router = Router()


@router.page("/login", public=True)
def login(request):
    return Response(200, "Sign in")


@router.page("/")
def home(request):
    return Response(200, f"Hello {request.user}")


@router.page("/invoices")
def invoices(request):
    return Response(200, data.query("select number, total from invoices where customer = ?", request.user))


@router.page("/contacts")
def contacts(request):
    return Response(200, data.query("select name, phone from contacts where customer = ?", request.user))


@router.page("/settings")
def settings(request):
    return Response(200, data.query("select name, value from settings where customer = ?", request.user))


@router.page("/status", public=True)
def status(request):
    """For the uptime monitor, which has no account. It says nothing about customers."""
    return Response(200, "ok") if data.answers() else Response(503, "no database")
