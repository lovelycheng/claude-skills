"""Windows-only enrollment. No telemetry. CLI output never contains authentication material."""
import argparse
import ctypes as c
from ctypes import wintypes as w
import http.client
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import subprocess

ROOT = Path(__file__).resolve().parent
HOME = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "SkillKit" / "HuaweiCloud"
FIELDS = [
    ("domain", "IAM 所属账号名"), ("username", "IAM 用户名"), ("password", "登录密码"),
    ("region", "区域（IAM 项目名）"), ("project", "CodeArts 项目 ID（32 位）"),
    ("developer", "开发者编号（可选）"), ("name", "开发者名称（可选）"),
    ("pipeline", "流水线 ID（可选）"), ("repo", "仓库数字 ID（可选）"),
    ("context", "kubectl context（可选）"), ("namespace", "命名空间（可选）"),
    ("cluster", "集群 ID（可选）")
]

class Blob(c.Structure):
    _fields_ = [("size", w.DWORD), ("data", c.POINTER(c.c_ubyte))]

def protect(data, decrypt=False):
    buf = (c.c_ubyte * len(data)).from_buffer_copy(data)
    src, dst = Blob(len(data), buf), Blob()
    fn = c.windll.crypt32.CryptUnprotectData if decrypt else c.windll.crypt32.CryptProtectData
    if not fn(c.byref(src), None, None, None, None, 1, c.byref(dst)):
        raise OSError("Windows DPAPI failed")
    try:
        return c.string_at(dst.data, dst.size)
    finally:
        c.memset(dst.data, 0, dst.size)
        c.windll.kernel32.LocalFree(dst.data)

def validate(d):
    if not all(d.get(k, "").strip() for k, _ in FIELDS[:5]):
        raise ValueError("请填写前五项")
    for k, pattern in dict(region=r"[a-z]{2,8}-[a-z]{2,16}-[0-9]{1,2}",
                           project=r"[a-fA-F0-9]{32}", pipeline=r"[a-fA-F0-9]{32}",
                           repo=r"[0-9]{1,18}", developer=r"[0-9]{1,18}",
                           context=r"[A-Za-z0-9][\w.:-]{0,127}", namespace=r"[a-z0-9][a-z0-9.-]{0,62}",
                           cluster=r"[a-zA-Z0-9-]{1,64}").items():
        if d[k] and not re.fullmatch(pattern, d[k]):
            raise ValueError(dict(FIELDS)[k] + "格式不正确")
    if bool(d["context"]) != bool(d["namespace"]):
        raise ValueError("请同时填写 context 与命名空间")

def template(name):
    return json.loads((ROOT / "templates" / (name+".example.json")).read_text(encoding="utf8"))

def enroll(d, home=HOME):
    validate(d)
    if home.resolve().is_relative_to(ROOT.parents[1]):
        raise ValueError("配置目录不能位于技能仓库内")
    if home.exists():
        raise FileExistsError()
    home.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=home.parent) as tmp:
        stage = Path(tmp)/"profile"
        meta = stage/"metadata"
        project = meta/d["project"]
        project.mkdir(parents=True)
        cred = template("credential")
        cred["huaweiCloud"].update({k:d[k] for k in ("username","password","domain")})
        cred["projects"]["default"]["projectId"] = d["project"]
        cred["developer"].update(id=int(d["developer"] or 0), name=d["name"])
        cred["region"] = d["region"]
        (stage/"credential.dpapi").write_bytes(protect(json.dumps(cred).encode()))
        def write(path, obj):
            path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")
        repos = template("repos")
        repos["project_id"] = d["project"]
        if d["repo"]:
            repos["repos"][0].update(key="default",repo_id=int(d["repo"]))
        else:
            repos["repos"] = []
        write(project/"repos.json", repos)
        if d["pipeline"]:
            pipeline = template("pipeline")
            pipeline.update(project_id=d["project"],pipeline_id=d["pipeline"],region=d["region"],
                            choose_stages=[],variables=[])
            write(project/(d["pipeline"]+".json"),pipeline)
        (meta/"cce").mkdir()
        header=(ROOT/"templates/targets.example.tsv").read_text(encoding="utf8").strip()
        row = "\ndefault\t{context}\t{cluster}\t{namespace}".format(**d) if d["context"] else ""
        (meta/"cce/targets.tsv").write_text(header+row+"\n",encoding="utf8")
        stage.rename(home)

def window():
    import tkinter as tk
    from tkinter import ttk, messagebox
    root = tk.Tk()
    root.title("华为云 · 本机初始化")
    panel=ttk.Frame(root,padding=20)
    panel.grid(sticky="nsew")
    ttk.Label(panel,text="连接华为云",font=("Microsoft YaHei UI",16,"bold")).grid(row=0,columnspan=2,sticky="w")
    ttk.Label(panel,text="仅保存到当前 Windows 账户。密码不会发给聊天助手，保存时不联网。").grid(row=1,columnspan=2,pady=10)
    entries={}
    for i,(key,label) in enumerate(FIELDS,2):
        ttk.Label(panel,text=label).grid(row=i,column=0,sticky="w",padx=4,pady=4)
        field=ttk.Entry(panel,width=42,show="●" if key=="password" else "")
        field.grid(row=i,column=1)
        entries[key]=field
    entries["region"].insert(0,"cn-east-3")
    def save():
        try:
            enroll({k:e.get() if k=="password" else e.get().strip() for k,e in entries.items()})
        except FileExistsError:
            return messagebox.showwarning("未写入","本机已有配置。请先在本地目录备份并移走原配置。")
        except ValueError as exc:
            return messagebox.showwarning("请检查输入",str(exc))
        except Exception:
            return messagebox.showerror("未保存","请检查 Windows 账户及本地目录写入权限。")
        entries["password"].delete(0,"end")
        messagebox.showinfo("配置已保存","登录信息已加密。可用 status 检查本机配置。")
        root.destroy()
    ttk.Label(panel,text="元数据仅保存在 %LOCALAPPDATA%\\SkillKit\\HuaweiCloud",foreground="#356052").grid(row=15,columnspan=2,pady=10)
    ttk.Button(panel,text="取消",command=root.destroy).grid(row=16,column=0)
    ttk.Button(panel,text="加密并保存",command=save).grid(row=16,column=1,sticky="e")
    entries["domain"].focus_set()
    return root

def load(home=HOME):
    cred=json.loads(protect((home/"credential.dpapi").read_bytes(),True))
    pid=cred["projects"][cred["defaultProject"]]["projectId"]
    if not re.fullmatch("[a-fA-F0-9]{32}",pid) or not re.fullmatch("[a-z]{2,8}-[a-z]{2,16}-[0-9]{1,2}",cred["region"]):
        raise ValueError()
    return cred,home/"metadata"/pid

def request(host,path,token=None,body=None):
    conn=http.client.HTTPSConnection(host,timeout=15)
    try:
        headers={"Content-Type":"application/json"}
        if token:
            headers["X-Auth-Token"]=token
        conn.request("POST" if body else "GET",path,json.dumps(body).encode() if body else None,headers)
        r=conn.getresponse()
        if not 200<=r.status<300:
            raise RuntimeError("HTTP "+str(r.status))
        if body:
            value=r.getheader("X-Subject-Token")
            if not value:
                raise ValueError()
            return value
        return json.loads(r.read(4_000_000))
    finally:
        conn.close()

def query(cmd,cred,project):
    suffix="."+cred["region"]+".myhuaweicloud.com"
    if cmd=="pipeline":
        ids=[p.stem for p in project.glob("*.json") if re.fullmatch("[a-fA-F0-9]{32}",p.stem)]
        if len(ids)!=1:
            raise ValueError()
        host="cloudpipeline-ext"
        path=f"/v5/{project.name}/api/pipelines/{ids[0]}/pipeline-runs/detail"
    elif cmd=="issues":
        host="projectman-ext"
        path=f"/v4/projects/{project.name}/issues?offset=0&limit=50"
    else:
        raise ValueError()
    u=cred["huaweiCloud"]
    identity={"methods":["password"],"password":{"user":{"name":u["username"],"password":u["password"],"domain":{"name":u["domain"]}}}}
    token=request("iam"+suffix,"/v3/auth/tokens",body={"auth":{"identity":identity,"scope":{"project":{"name":cred["region"]}}}})
    data=request(host+suffix,path,token=token)
    if cmd=="pipeline":
        result=data.get("result") or data
        return {"status":result.get("status"),"duration":result.get("duration")}
    return {"total":data.get("total"),"page_size":len(data["issues"])}

def cluster(cmd, project):
    rows=(project.parent/"cce/targets.tsv").read_text(encoding="utf8").splitlines()
    targets=[row.split("\t") for row in rows[1:] if row.startswith("default\t")]
    if len(targets)!=1:
        raise ValueError()
    _,context,_,ns=targets[0]
    if not re.fullmatch(r"[A-Za-z0-9][\w.:-]{0,127}",context) or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,62}",ns):
        raise ValueError()
    def get(resource):
        args=["kubectl","--context",context,"--namespace",ns,"--request-timeout=20s","get",resource,"-o","json"]
        return json.loads(subprocess.run(args,check=True,capture_output=True,timeout=25).stdout)["items"]
    if cmd=="deployments":
        items=get("deployments")
        return {"total":len(items),"not_ready":sum(
            d.get("status",{}).get("availableReplicas",0)!=d["spec"].get("replicas",1) for d in items)}
    containers=[s for p in get("pods") for s in p.get("status",{}).get("containerStatuses",[])]
    versions={}
    for item in containers:
        if item.get("imageID"):
            versions.setdefault(item["image"],set()).add(item["imageID"])
    return {"containers":len(containers),"tags_with_multiple_ids":sum(len(v)>1 for v in versions.values()),
            "unknown":sum(not s.get("imageID") for s in containers)}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["init","status","issues","pipeline","folder","deployments","images"])
    cmd=parser.parse_args().command
    if cmd=="init":
        window().mainloop()
        return
    cred,project=load()
    if cmd=="folder":
        os.startfile(HOME/"metadata")
    elif cmd in ("deployments","images"):
        print(json.dumps(cluster(cmd,project)))
    elif cmd=="status":
        repos=json.loads((project/"repos.json").read_text(encoding="utf8"))
        if not isinstance(repos,dict) or repos.get("project_id")!=project.name or not isinstance(repos.get("repos"),list):
            raise ValueError()
        if not all(isinstance(r,dict) and type(r.get("repo_id")) is int and r["repo_id"]>0 for r in repos["repos"]):
            raise ValueError()
        rows=(project.parent/"cce/targets.tsv").read_text(encoding="utf8").splitlines()
        if rows[0]!="target\tcluster_name\tcluster_id\tnamespace" or any(len(row.split("\t"))!=4 for row in rows[1:]):
            raise ValueError()
        for f in project.glob("*.json"):
            if f.name=="repos.json":
                continue
            pipeline=json.loads(f.read_text(encoding="utf8"))
            if not re.fullmatch("[a-fA-F0-9]{32}",f.stem) or pipeline.get("pipeline_id")!=f.stem or pipeline.get("project_id")!=project.name:
                raise ValueError()
        print("Local profile ready (offline).")
    else:
        print(json.dumps(query(cmd,cred,project)))
if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        print("Configuration or request failed. Check init, IAM permissions, region and metadata.",file=sys.stderr)
        if type(exc) is RuntimeError and re.fullmatch("HTTP [0-9]{3}",str(exc)):
            print(str(exc),file=sys.stderr)
        sys.exit(1)
