from .kitchen import add, find
from .routing import route

USUAL = {
    "service": "buffet",
    "crew": 2,
    "avoid": [],
}


@route("POST", "/clients")
def new_client(kitchen, given):
    chosen = {key: given[key] for key in ("service", "crew") if key in given}
    return add(kitchen.clients, given["id"], USUAL | {"name": given["name"]} | chosen)


@route("GET", "/clients/<client_id>")
def show_client(kitchen, given, client_id):
    return find(kitchen.clients, client_id)


@route("POST", "/clients/<client_id>/avoid")
def avoid(kitchen, given, client_id):
    client = find(kitchen.clients, client_id)
    if given["ingredient"] not in client["avoid"]:
        client["avoid"].append(given["ingredient"])
    return client
