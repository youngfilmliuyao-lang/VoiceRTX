import sys,os,time,json,traceback,hashlib,threading,subprocess
from pathlib import Path
reply=sys.stdout
sys.stderr=sys.stdout=open("worker.log","a",encoding="utf8",buffering=1)
os.environ.update(USE_HUB_KERNELS="NO",HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",GRADIO_ANALYTICS_ENABLED="False")
import torch,numpy as np,soundfile as sf
_NO_WINDOW={"creationflags":0x08000000} if os.name=="nt" else {}
def sync():
 torch.cuda.synchronize()
 return time.perf_counter()
omni=sys.argv[1]=="OmniVoice"
if not torch.cuda.is_available():raise RuntimeError("CUDA unavailable")
if omni:
 from omnivoice import OmniVoice
 t=sync()
 model=OmniVoice.from_pretrained(str(Path("omni").resolve()),device_map="cuda:0",dtype=torch.float16,use_kernels=False).eval()
 load=sync()-t
 devices={str(p.device) for p in model.parameters()}
 print(devices,load,torch.__version__)
 assert devices=={"cuda:0"}
 cache={}
else:
 from core import Engine
 e=Engine()
 load=e.load
@torch.inference_mode()
def run(name,lang,text,mode="icl",seed=None,label=None,speed=1):
 if not omni:return e.run(name,mode,[("0",lang,text)],str(time.time_ns()))
 f=Path("voices")/(name+".wav")
 ref=f.with_suffix(".txt").read_text(encoding="utf8").strip()
 if not ref:raise ValueError("OmniVoice 需要参考录音逐字稿")
 t=sync()
 key=hashlib.sha256(f.read_bytes()+ref.encode()).digest()
 if key not in cache:
  a,s=sf.read(f,dtype="float32")
  cache[key]=model.create_voice_clone_prompt(ref_audio=(torch.from_numpy(a),s),ref_text=ref,preprocess_prompt=False)
 prep=sync()-t
 code={"Japanese":"ja","English":"en","Korean":"ko","Thai":"th","Spanish":"es","Chinese":"zh"}[lang]
 samples=[]
 done=threading.Event()
 def monitor():
  while not done.is_set():
   try:
    data=subprocess.check_output(["nvidia-smi","-i","0","--query-gpu=utilization.gpu,memory.used,power.draw","--format=csv,noheader,nounits"],**_NO_WINDOW)
    samples.append([0.0 if "N/A" in x else float(x) for x in data.decode().strip().split(",")])
   except Exception:
    pass
   done.wait(.15)
 if seed!=None:torch.manual_seed(seed)
 th=threading.Thread(target=monitor,daemon=True)
 if label:th.start()
 torch.cuda.reset_peak_memory_stats()
 t=sync()
 try:
  w=model.generate(text=text,language=code,voice_clone_prompt=cache[key],speed=speed,num_step=32)[0]
  elapsed=sync()-t
 finally:
  done.set()
  if label:th.join()
 assert np.isfinite(w).all() and abs(w).max()>.001
 path=Path("output")/((label or str(time.time_ns()))+"_"+code+".wav")
 path.parent.mkdir(exist_ok=True)
 sf.write(path,w,24000)
 sec=len(w)/24000
 return dict(files=[str(path)],load=load,prep=prep,time=elapsed,audio=sec,speed=sec/elapsed,rtf=elapsed/sec,peakMiB=torch.cuda.max_memory_allocated()/2**20,gpuMax=np.max(samples,0).tolist() if samples else None,device=str(model.device),dtype=str(model.dtype))
for line in sys.stdin:
 try:r=run(**json.loads(line))
 except Exception as exc:
  traceback.print_exc()
  r=dict(error=str(exc))
 print("@@RESULT "+json.dumps(r),file=reply,flush=True)



