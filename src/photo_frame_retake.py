"""Photo Frame Retake."""
import argparse
import json
import sys
from pathlib import Path



def run(data):
    """Queue one retake for the requested rejected frame."""
    frames = data["frames"]
    indexed = {frame["id"]: frame for frame in frames}
    if len(indexed) != len(frames):
        raise ValueError("duplicate frame ID")
    request = data["retake"]
    frame = indexed.get(request["id"])
    if frame is None or frame["approved"]:
        raise ValueError("retake requires a rejected frame")
    exposure = request["exposure"]
    if type(exposure) is not int or exposure < 1 or exposure == frame["exposure"]:
        raise ValueError("retake requires a different positive exposure")
    return {
        "approved": [item["id"] for item in frames if item["approved"]],
        "jobs": [{"id": frame["id"], "attempt": 2, "exposure": exposure}],
        "history": [
            {"attempt": 1, "exposure": frame["exposure"], "status": "rejected"},
            {"attempt": 2, "exposure": exposure, "status": "queued"},
        ],
    }


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
