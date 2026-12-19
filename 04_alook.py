"""Prepare a local review note without sending anything to Alook."""
import argparse
import json
from common import ROOT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--daytona", action="store_true", help="Read the downloaded sandbox report")
args = parser.parse_args()
source = ROOT / "daytona-results" if args.daytona else ROOT
report = source / "report.json"
if not report.is_file():
    parser.error("Run 02_daytona_run_code.py first." if args.daytona else "Run smoke.py first.")
rows = json.loads(report.read_text(encoding="utf-8"))
lines = [
    "# TrialRun practice review",
    "",
    "Scripted checkouts from " + ("Daytona" if args.daytona else "local Chromium"),
    "",
    "| Mode | Signup | Long flow | Total SGD | New accounts | Verdict |",
    "|---|---|---|---|---|---|",
]
for row in rows:
    total = row["total"] if row["total"] is not None else "-"
    lines.append(f"| {row['mode']} | {row['registered']} | {row['long_flow']} | "
                 f"{total} | {row['created']} | {row['verdict']} |")
lines += ["", "Compare the two guest outcomes. Which account check would catch a regression?"]
note = ROOT / "alook-review.md"
note.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Prepared alook-review.md locally. Review it before sharing. Nothing was sent.")
