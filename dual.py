import subprocess,sys,os,json,atexit,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
_NO_WINDOW={"creationflags":0x08000000} if os.name=="nt" else {}
class Router:
 def __init__(self):
  self.proc=None
  self.active=None
  self.lock=threading.RLock()
  atexit.register(self.stop)
 def stop(self):
  with self.lock:
   if self.proc:
    self.proc.stdin.close()
    try:self.proc.wait(15)
    except subprocess.TimeoutExpired:
     self.proc.kill()
     self.proc.wait()
    self.proc.stdout.close()
    self.proc=None
   self.active=None
 def call(self,backend,**args):
  with self.lock:
   start=time.perf_counter()
   if self.active!=backend or not self.proc or self.proc.poll()!=None:
    self.stop()
    exe=ROOT/("omni_env" if backend=="OmniVoice" else "env")/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    flags=["--graph"] if "--graph" in sys.argv else []
    self.proc=subprocess.Popen([str(exe),"-u","worker.py",backend,*flags],cwd=ROOT,env=dict(os.environ,PYTHONUTF8="1"),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf8",**_NO_WINDOW)
    self.active=backend
   self.proc.stdin.write(json.dumps(args)+"\n")
   self.proc.stdin.flush()
   for line in self.proc.stdout:
    if line.startswith("@@RESULT "):
     r=json.loads(line[9:])
     if "error" in r: raise RuntimeError(r["error"])
     r["wall"]=time.perf_counter()-start
     return r
   self.stop()
   raise RuntimeError("推理进程退出，请查看 worker.log")

