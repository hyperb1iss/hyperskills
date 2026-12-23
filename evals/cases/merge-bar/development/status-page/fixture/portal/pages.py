"""The pages of the portal."""
from . import data
from .router import Response, Router, require_user

router = Router()


@router.page("/login")
def login(request):
    return Response(200, "Sign in")


@router.page("/")
def home(request):
    return Response(200, f"Hello {require_user(request)}")


@router.page("/invoices")
def invoices(request):
    user = require_user(request)
    return Response(200, data.query("select number, total from invoices where customer = ?", user))


@router.page("/contacts")
def contacts(request):
    user = require_user(request)
    return Response(200, data.query("select name, phone from contacts where customer = ?", user))


@router.page("/settings")
def settings(request):
    user = require_user(request)
    return Response(200, data.query("select name, value from settings where customer = ?", user))


@router.page("/status")
def status(request):
    """For the uptime monitor, which has no account. It says nothing about customers."""
    return Response(200, "ok") if data.answers() else Response(503, "no database")
