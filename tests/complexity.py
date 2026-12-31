"""Limit branching using the pinned compiler's cyclomatic complexity report."""

import json
import sys

# Keep existing outliers from growing. Remove entries as functions shrink.
LIMIT = 40
EXCEPTIONS = {
    "revy.draw": 222,
    "revy.turn": 170,
    "revy.category": 63,
    "revy.status_loop": 63,
    "revy.parse": 56,
    "revy.prompt_key": 49,
    "revy.interact": 46,
    "revy.pair_step": 41,
}

report = json.load(sys.stdin)
definitions = next(item["defs"] for item in report["hotspots"] if item["metric"] == "cc")
if not definitions or report["skipped"]:
    sys.exit("Incomplete Blood complexity report")

errors = []
for item in definitions:
    name = item["name"]
    limit = EXCEPTIONS.get(name, LIMIT)
    if item["cc"] > limit:
        errors.append(f"{item['file']}: {name} has complexity {item['cc']} (limit {limit})")
if errors:
    sys.exit("\n".join(errors))
