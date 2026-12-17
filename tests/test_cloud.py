import unittest,os,tempfile,sys,subprocess,json
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'plugins/huawei-cloud'))
import cloud

class Offline(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.local=Path(tmp.name)
        self.home=self.local/'SkillKit/HuaweiCloud'
        self.d=dict.fromkeys(dict(cloud.FIELDS),'')
        self.d.update(username='fake-user',domain='fake-domain',password='fake-pw-ü',region='cn-east-3',project='a'*32)
        self.guard=patch.object(cloud.http.client,'HTTPSConnection',side_effect=AssertionError('network'))
        self.guard.start()
        self.addCleanup(self.guard.stop)
    def status(self,ok):
        r=subprocess.run([sys.executable,'-B',cloud.__file__,'status'],capture_output=True,env={**os.environ,'LOCALAPPDATA':str(self.local)})
        self.assertEqual(r.returncode,0 if ok else 1)
        for k in ['username','domain','password','project']:
            self.assertNotIn(self.d[k].encode(),r.stdout+r.stderr)
    def test_enroll(self):
        self.status(False)
        cloud.enroll(self.d,self.home)
        self.status(True)
        c,p=cloud.load(self.home)
        self.assertEqual(p.name,self.d['project'])
        self.assertEqual(c['huaweiCloud']['password'],self.d['password'])
        self.assertEqual(json.loads((p/'repos.json').read_bytes())['repos'],[])
        for f in self.home.rglob('*'):
            if f.is_file():
                self.assertNotIn(b'fake-',f.read_bytes())
        with self.assertRaises(FileExistsError):
            cloud.enroll(dict(self.d,password='replacement'),self.home)
        self.assertEqual(cloud.load(self.home)[0],c)
        (self.home/'credential.dpapi').write_bytes(b'corrupted')
        self.status(False)
    def test_optional(self):
        cloud.enroll(dict(self.d,pipeline='b'*32,repo='1234',context='demo',namespace='sample'),self.home)
        c,p=cloud.load(self.home)
        self.assertEqual(json.loads((p/'repos.json').read_bytes())['repos'][0]['repo_id'],1234)
        self.assertIn('demo\t\tsample',(p.parent/'cce/targets.tsv').read_text())
        with patch.object(cloud,'request',side_effect=['dummy',{'result':{'status':'OK'}},'dummy',{'issues':[{}],'total':1}]):
            self.assertEqual(cloud.query('pipeline',c,p)['status'],'OK')
            self.assertEqual(cloud.query('issues',c,p)['total'],1)
    def test_validation(self):
        for key,val in [('username',''),('project','../x'),('context','only'),('region','https://example.invalid')]:
            with self.assertRaises(ValueError):
                cloud.enroll(dict(self.d,**{key:val}),self.home)
            self.assertFalse(self.home.exists())
    def test_partial(self):
        with patch.object(cloud,'protect',side_effect=OSError()):
            with self.assertRaises(OSError):
                cloud.enroll(self.d,self.home)
        self.assertFalse(self.home.exists())
        self.assertFalse(list(self.home.parent.iterdir()))
    def test_window(self):
        import tkinter as tk
        from tkinter import ttk
        original=tk.Tk
        def hidden(*args,**kwargs):
            r=original(*args,**kwargs)
            r.withdraw()
            return r
        with patch.object(tk,'Tk',hidden), patch.object(cloud,'enroll') as enroll:
            r=cloud.window()
            panel=r.winfo_children()[0]
            entries=[w for w in panel.winfo_children() if isinstance(w,ttk.Entry)]
            self.assertEqual(len(entries),len(cloud.FIELDS))
            self.assertTrue(entries[2].cget('show'))
            buttons=[w for w in panel.winfo_children() if isinstance(w,ttk.Button)]
            next(w for w in buttons if w.cget('text')=='取消').invoke()
            enroll.assert_not_called()
    def test_cluster(self):
        cloud.enroll(dict(self.d,context="demo",namespace="sample"),self.home)
        _,p=cloud.load(self.home)
        data={"items":[{"spec":{"replicas":2},"status":{"availableReplicas":1}}]}
        with patch.object(cloud.subprocess,"run") as run:
            run.return_value.stdout=json.dumps(data)
            self.assertEqual(cloud.cluster("deployments",p),{"total":1,"not_ready":1})
            self.assertEqual(run.call_args.args[0][1:5],["--context","demo","--namespace","sample"])
            data={"items":[{"status":{"containerStatuses":[{"image":"example","imageID":"v1"},{"image":"example","imageID":"v2"},{}]}}]}
            run.return_value.stdout=json.dumps(data)
            self.assertEqual(cloud.cluster("images",p),{"containers":3,"tags_with_multiple_ids":1,"unknown":1})
            (p.parent/"cce/targets.tsv").write_text("header\ndefault\t--invalid\t\tsample\n")
            with self.assertRaises(ValueError):
                cloud.cluster("images",p)
            self.assertEqual(run.call_count,2)
    def test_endpoint(self):
        cloud.enroll(self.d,self.home)
        c,p=cloud.load(self.home)
        with patch.object(cloud,"request",side_effect=["dummy",{"issues":[],"total":0}]) as req:
            cloud.query("issues",c,p)
            self.assertEqual(req.call_args_list[0].args[0],"iam.cn-east-3.myhuaweicloud.com")
            self.assertEqual(req.call_args_list[1].args[0],"projectman-ext.cn-east-3.myhuaweicloud.com")
            self.assertNotIn(self.d["password"],str(req.call_args_list[1]))
    def test_malformed(self):
        cloud.enroll(self.d,self.home)
        _,p=cloud.load(self.home)
        (p/'repos.json').write_text('[]')
        self.status(False)

if __name__=='__main__':unittest.main()
