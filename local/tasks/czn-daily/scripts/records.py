"""Run-local timestamped notes and reviewed Markdown evidence, no game input."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "runs"


def record(folder, action, values):
    run = (ROOT / folder).resolve()
    if (len(run.relative_to(ROOT.resolve()).parts) != 3 or not run.is_dir()
            or not re.fullmatch(r"[\w-]+/[\d-]+/[\w-]+", folder)):
        raise ValueError("Use an existing instance/day/run")
    if action == "note":
        if len(values) != 1 or len(values[0].splitlines()) != 1:
            raise ValueError("Supply one line")
        stamp = datetime.now().astimezone().isoformat(timespec="seconds")
        with (run / "journal.md").open("a", encoding="utf8") as stream:
            stream.write(f"\n- {stamp} {values[0]}\n")
        return
    with (run / "captures.jsonl").open(encoding="utf8") as stream:
        indexed = {e["path"]: e["time"] for e in map(json.loads, stream)}
    lines = []
    for item in values:
        name, _, caption = item.partition("=")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name) or not caption:
            raise ValueError("Use filename-without-extension=verified-caption")
        path = "evidence/" + name + ".png"
        if path not in indexed or not (run / path).is_file():
            raise ValueError("Missing capture " + name)
        label = caption.replace("[", "(").replace("]", ")")
        lines.append(f'{indexed[path]} · {label}\n\n![{label}]({path})')
    print("\n\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder")
    parser.add_argument("action", choices=["note", "figures"])
    parser.add_argument("values", nargs="+")
    args = parser.parse_args()
    record(args.folder, args.action, args.values)
