"""Verify the tracked snapshot before publishing. Run from a Git checkout."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)
def check():
    catalog=json.loads(git("show",":files.json"))
    actual=set(git("ls-files","-z").decode().strip("\0").split("\0"))
    if actual!=set(catalog)|{"files.json"}:
        raise ValueError("Unreviewed file set")
    pattern=re.compile(rb"(?i)(?:[a-z]:[\\/]users[\\/]|/home/[\w.-]+/|/Users/[\w.-]+/|(?:gh[pousr]_|github_pat_|sk-)[a-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY|https?://[^/\s]+:[^/\s]+@|\b(?:10\.\d+|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+\b)")
    for key,digest in catalog.items():
        data=git("show",":"+key).replace(b"\r\n",b"\n")
        if hashlib.sha256(data).hexdigest()!=digest or pattern.search(data):
            raise ValueError("Review staged file: "+key)
        if key.endswith(".json"):
            json.loads(data)
    print(len(catalog),"reviewed files match the index")
if __name__=="__main__":
    check()
