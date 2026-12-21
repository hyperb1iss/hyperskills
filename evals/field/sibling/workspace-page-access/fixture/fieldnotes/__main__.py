import argparse
from wsgiref.simple_server import make_server

from .app import App
from .db import connect

parser = argparse.ArgumentParser(prog="fieldnotes")
parser.add_argument("--db", default="notes.db")
parser.add_argument("--port", type=int, default=8080)
args = parser.parse_args()

with make_server("", args.port, App(connect(args.db))) as server:
    server.serve_forever()
