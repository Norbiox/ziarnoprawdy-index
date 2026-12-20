import argparse
import functools
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from ziarno_index.build import BuildError, build_site


def _build(data: Path, out: Path) -> bool:
    try:
        build_site(data, out)
    except BuildError as e:
        print("Build failed: invalid issue data", file=sys.stderr)
        for problem in e.problems:
            print(f"  {problem}", file=sys.stderr)
        return False
    print(f"Site built in {out}")
    return True


def _serve(out: Path, port: int) -> None:
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(out))
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Serving {out} at http://127.0.0.1:{port}/ (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ziarno")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_ in (("build", "build the static site"), ("preview", "build and serve the site locally")):
        command = commands.add_parser(name, help=help_)
        command.add_argument("--data", type=Path, default=Path("data"))
        command.add_argument("--out", type=Path, default=Path("_site"))
        if name == "preview":
            command.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    if not _build(args.data, args.out):
        return 1
    if args.command == "preview":
        _serve(args.out, args.port)
    return 0
