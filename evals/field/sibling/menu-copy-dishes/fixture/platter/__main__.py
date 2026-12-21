import argparse
from wsgiref.simple_server import make_server

from .app import App
from .kitchen import Kitchen

parser = argparse.ArgumentParser(prog="platter")
parser.add_argument("--data", default="data/kitchen.json")
parser.add_argument("--port", type=int, default=8050)
args = parser.parse_args()

with make_server("", args.port, App(Kitchen.open(args.data))) as server:
    server.serve_forever()
