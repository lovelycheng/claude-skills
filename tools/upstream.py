"""Print commands for review without downloading or installing anything."""
from pathlib import Path
import json
import re
import argparse
from collections import defaultdict

def plan(names):
    catalog=json.loads((Path(__file__).resolve().parents[1]/"upstream.json").read_text(encoding="utf8"))
    groups=defaultdict(list)
    for name in names or sorted(catalog):
        if name not in catalog or not re.fullmatch(r"[a-z0-9][a-z0-9-]*",name):
            raise ValueError("Unknown skill")
        repo=catalog[name]
        if not re.fullmatch(r"[A-Za-z0-9][\w.-]*/[A-Za-z0-9][\w.-]*",repo):
            raise ValueError("Invalid source")
        groups[repo].append(name)
    for repo,skills in groups.items():
        print("# https://github.com/"+repo)
        print("npx skills add "+repo+" --list")
        for skill in skills:
            print("npx skills add "+repo+" --skill "+skill)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Print only. Nothing will be installed.")
    parser.add_argument("names",nargs="*")
    plan(parser.parse_args().names)
