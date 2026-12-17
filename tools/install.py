"""Install a portable snapshot without replacing or copying untracked files."""
from pathlib import Path
import argparse
import json
import os
import shutil
import tempfile
import hashlib

BASE=Path(__file__).resolve().parents[1]
def install(destination,apply,selected):
    sources=json.loads((BASE/"files.json").read_text(encoding="utf8"))
    dirs={p.name:p for p in (BASE/"skills").iterdir() if (p/"SKILL.md").is_file()}
    if not selected:
        selected=sorted(dirs)
    for name in selected:
        if name not in dirs:
            raise ValueError("Unknown skill: "+name)
        if name=="code-review" and "to-business-scenarios" not in selected:
            selected.append("to-business-scenarios")
    for name in selected:
        target=destination/name
        if os.path.lexists(target):
            print("skip existing",name)
            continue
        entries=[f for f in sources if f.startswith("skills/"+name+"/")]
        if "skills/"+name+"/SKILL.md" not in entries:
            raise ValueError("Skill missing from manifest")
        for f in entries:
            p=BASE/f
            if not p.resolve().is_relative_to(dirs[name].resolve()) or ".." in Path(f).parts:
                raise ValueError("Unexpected path")
            if hashlib.sha256(p.read_bytes().replace(b"\r\n",b"\n")).hexdigest()!=sources[f]:
                raise ValueError("Changed source: "+f)
        if apply:
            destination.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=destination) as tmp:
                folder=Path(tmp)/name
                for f in entries:
                    out=folder/(BASE/f).relative_to(dirs[name])
                    out.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(BASE/f,out)
                if os.path.lexists(target):
                    raise FileExistsError(target)
                folder.rename(target)
        print("installed" if apply else "preview",name)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--dest",type=Path,default=Path.home()/".codex/skills")
    parser.add_argument("--apply",action="store_true")
    parser.add_argument("names",nargs="*")
    args=parser.parse_args()
    install(args.dest.expanduser(),args.apply,args.names)
