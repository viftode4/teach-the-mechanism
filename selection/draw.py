"""Commit a host's entire mechanism frame, then draw from auditor-supplied entropy."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re


FIELDS = ("case_id", "family", "item", "operation", "status", "reason", "evidence")
STATUSES = ("eligible", "provisional", "excluded")
CODE = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
HEX = re.compile(r"[a-f0-9]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_new(path, data):
    with path.open("xb") as file:
        file.write(data)


def freeze(args):
    with args.inventory.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        require(tuple(reader.fieldnames or ()) == FIELDS, "Use the supplied inventory header")
        rows = list(reader)
    require(rows, "Inventory cannot be empty")
    for row in rows:
        require(set(row) == set(FIELDS) and all(isinstance(value, str) for value in row.values()),
                "Every row must have exactly the supplied columns")
        require(CODE.fullmatch(row["case_id"]) and CODE.fullmatch(row["family"]),
                "Case and family codes must be lowercase ASCII slugs")
        require(row["status"] in STATUSES, f"{row['case_id']}: invalid status")
        require(all(row[key].strip() for key in ("item", "operation", "reason", "evidence")),
                f"{row['case_id']}: item, operation, reason and evidence are required")
    require(len({row["case_id"] for row in rows}) == len(rows), "Repeated case code")
    if args.cohort != "development":
        require(not any(row["status"] == "provisional" for row in rows),
                "Resolve every provisional row before freezing a held-out frame")
    accepted = {"eligible", "provisional"} if args.cohort == "development" else {"eligible"}
    pool = [row for row in rows if row["status"] in accepted]
    require(len({row["family"] for row in pool}) == len(pool), "Repeated family in eligible pool")
    require(1 <= args.count <= len(pool), "Draw size must fit the eligible pool")
    require(CODE.fullmatch(args.frame_id), "Invalid frame code")
    require(args.scope.strip(), "Describe the inventory universe")
    frame = {"schema": "host-mechanism-draw-v1", "frame_id": args.frame_id,
             "cohort": args.cohort, "scope": args.scope, "count": args.count,
             "rows": sorted(rows, key=lambda row: row["case_id"])}
    data = encode(frame)
    write_new(args.output, data)
    print(sha(data))


def draw(args):
    data = args.frame.read_bytes()
    require(HEX.fullmatch(args.commitment) and sha(data) == args.commitment,
            "Frame differs from the auditor's recorded commitment")
    require(HEX.fullmatch(args.entropy), "Supply the auditor's 32 random bytes as lowercase hex")
    frame = json.loads(data)
    require(frame["schema"] == "host-mechanism-draw-v1", "Unsupported frame schema")
    accepted = {"eligible", "provisional"} if frame["cohort"] == "development" else {"eligible"}
    key = b"host-mechanism-draw-v1\0" + bytes.fromhex(args.commitment + args.entropy)
    pool = [row["case_id"] for row in frame["rows"] if row["status"] in accepted]
    ranked = sorted(pool, key=lambda case: (sha(key + case.encode()), case))
    result = {"frame_id": frame["frame_id"], "cohort": frame["cohort"],
              "frame_sha256": args.commitment, "auditor_entropy": args.entropy,
              "selected": ranked[:frame["count"]], "reserve_order": ranked[frame["count"]:],
              "counts": {status: sum(row["status"] == status for row in frame["rows"])
                         for status in STATUSES}}
    write_new(args.output, encode(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    first = commands.add_parser("freeze")
    first.add_argument("inventory", type=Path)
    first.add_argument("output", type=Path)
    first.add_argument("--frame-id", required=True)
    first.add_argument("--cohort", choices=("development", "primary", "replication"), required=True)
    first.add_argument("--scope", required=True)
    first.add_argument("--count", type=int, required=True)
    second = commands.add_parser("draw")
    second.add_argument("frame", type=Path)
    second.add_argument("commitment")
    second.add_argument("entropy")
    second.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        {"freeze": freeze, "draw": draw}[args.action](args)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
