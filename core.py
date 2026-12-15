import os,sys,time,threading,json,subprocess,hashlib,math
from pathlib import Path
os.chdir(Path(__file__).parent)
os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",GRADIO_ANALYTICS_ENABLED="False")
import torch,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from qwen_tts import Qwen3TTSModel
V=Path("voices")
O=Path("output")
V.mkdir(exist_ok=True)
O.mkdir(exist_ok=True)
texts=[
("kanji","Japanese","今日は東京から京都まで新幹線で行きます。京都駅に着いたら、まずは鴨川まで歩いてみようと思います。"),
("kana","Japanese","きょうはとうきょうからきょうとまでしんかんせんでいきます。きょうとえきについたら、まずはかもがわまであるいてみようとおもいます。"),
("en","English","Today I'm taking the bullet train from Tokyo to Kyoto. Once I get to Kyoto Station, I think I'll take a walk down to the Kamo River."),
("es","Spanish","Hoy voy de Tokio a Kioto en tren bala. Cuando llegue a la estación de Kioto, creo que lo primero que haré será dar un paseo hasta el río Kamo."),
("zh","Chinese","今天我从东京坐新干线去京都。到了京都站，我想先去鸭川散散步。")]
def save(name,file,txt,a=0,b=None):
 x,s=sf.read(file,always_2d=True)
 x=x[round(a*s):round(b*s) if b else None].mean(1)
 if not 1*s<=len(x)<=60*s or abs(x).max()<.001: raise ValueError("请使用有声的 1–60 秒录音")
 g=math.gcd(s,24000)
 sf.write(V/(name+".wav"),resample_poly(x,24000//g,s//g),24000)
 (V/(name+".txt")).write_text(txt.strip(),encoding="utf8")
if not (V/"EP001.wav").exists() and (V/"EP001.txt").exists():
 original=next(Path(".").glob("myvoice_*.wav"),None)
 if original:
  save("EP001",original,(V/"EP001.txt").read_text(encoding="utf8"),.53,7.60)
def _fnum(s):
 s=s.strip()
 return 0.0 if not s or "N/A" in s else float(s)
_NO_WINDOW={"creationflags":0x08000000} if os.name=="nt" else {}
_GPU_INFO=None
def gpu_info():
 global _GPU_INFO
 if _GPU_INFO is None:
  try:
   out=subprocess.check_output(["nvidia-smi","-i","0","--query-gpu=name,memory.total","--format=csv,noheader,nounits"],**_NO_WINDOW).decode().strip().split(",")
   _GPU_INFO=(out[0].strip(),_fnum(out[1]))
  except Exception:
   if torch.cuda.is_available():
    _GPU_INFO=(torch.cuda.get_device_name(0),round(torch.cuda.get_device_properties(0).total_memory/2**20))
   else:
    _GPU_INFO=("CPU",0.0)
 return _GPU_INFO
def gpu():
 try:
  return list(map(_fnum,subprocess.check_output(["nvidia-smi","-i","0","--query-gpu=utilization.gpu,memory.used,power.draw","--format=csv,noheader,nounits"],**_NO_WINDOW).decode().strip().split(",")))
 except Exception:
  return [0.0,0.0,0.0]
clock=time.perf_counter
def sync():
 torch.cuda.synchronize()
 return clock()
class Engine:
 def __init__(self):
  print("CUDA",torch.cuda.is_available(),torch.__version__,flush=True)
  assert torch.cuda.is_available(),"CUDA GPU is required"
  self.dtype=torch.bfloat16 if (torch.cuda.get_device_capability()[0]>=8 and torch.cuda.is_bf16_supported()) else torch.float16
  self.cache={}
  t=sync()
  self.fast="--graph" in sys.argv
  if self.fast:
   sys.path.insert(0,str(Path("graph").resolve()))
   from faster_qwen3_tts import FasterQwen3TTS
   self.g=FasterQwen3TTS.from_pretrained("models",device="cuda:0",dtype=self.dtype,max_seq_len=1024)
   self.m=self.g.model
  else:
   self.m=Qwen3TTSModel.from_pretrained("models",device_map="cuda:0",dtype=self.dtype,attn_implementation="sdpa")
  self.load=sync()-t
  devices={str(p.device) for p in self.m.model.parameters()}
  print(devices,self.load,torch.cuda.get_device_name(),self.dtype,flush=True)
  assert devices=={"cuda:0"}
 @torch.inference_mode()
 def prompt(self,name,mode):
  wav=V/(name+".wav")
  txt=wav.with_suffix(".txt").read_text(encoding="utf8") if mode=="icl" else ""
  if mode=="icl" and not txt: raise ValueError("请填写逐字稿")
  key=hashlib.sha256(wav.read_bytes()+txt.encode()).hexdigest()
  if key not in self.cache:
   from safetensors.torch import save_file,load_file
   from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem
   path=V/f"{name}.{mode}.safetensors"
   digest=path.with_suffix(".sha256")
   if __name__!="__main__" and path.exists() and digest.exists() and digest.read_text()==key:
    data=load_file(str(path),device="cuda:0")
    self.cache[key]=[VoiceClonePromptItem(data.get("code"),data["emb"],mode=="x",mode=="icl",txt or None)]
   else:
    self.cache[key]=self.m.create_voice_clone_prompt(ref_audio=str(wav),ref_text=txt or None,x_vector_only_mode=mode=="x")
    if __name__!="__main__":
     v=self.cache[key][0]
     data={"emb":v.ref_spk_embedding.contiguous()}
     if v.ref_code is not None: data["code"]=v.ref_code.contiguous()
     save_file(data,str(path))
     digest.write_text(key)
  return self.cache[key]
 @torch.inference_mode()
 def run(self,name,mode,items,label,monitor=False):
  t=sync()
  p=self.prompt(name,mode)
  prep=sync()-t
  samples=[]
  done=threading.Event()
  def watch():
   while not done.is_set():
    samples.append(gpu())
    done.wait(.35)
  th=threading.Thread(target=watch,daemon=True)
  if monitor: th.start()
  torch.cuda.reset_peak_memory_stats()
  t=sync()
  try:
   if self.fast:
    waves,s=self.g.generate_voice_clone(text=items[0][2],language=items[0][1],voice_clone_prompt=p,xvec_only=mode=="x",max_new_tokens=512,non_streaming_mode=True)
   else:
    waves,s=self.m.generate_voice_clone(text=[i[2] for i in items],language=[i[1] for i in items],voice_clone_prompt=p*len(items),max_new_tokens=512)
   elapsed=sync()-t
  finally:
   done.set()
   if monitor: th.join()
  files=[]
  for (id,_,_),w in zip(items,waves,strict=True):
   assert np.isfinite(w).all() and abs(w).max()>.001
   f=O/f"{label}_{mode}_{id}.wav"
   sf.write(f,w,s)
   files.append(str(f))
  sec=sum(map(len,waves))/s
  r=dict(files=files,load=self.load,prep=prep,time=elapsed,audio=sec,speed=sec/elapsed,rtf=elapsed/sec,peakMiB=torch.cuda.max_memory_allocated()/2**20,gpuMax=np.max(samples,0).tolist() if samples else None)
  print(json.dumps(r),flush=True)
  return r
if __name__=="__main__":
 e=Engine()
 folder=("graph_" if e.fast else "official_")+str(int(time.time()))
 (O/folder).mkdir()
 def test(m,items,k):
  torch.manual_seed(42)
  r=e.run("EP001",m,items,folder+"/"+k,True)
  with open(O/folder/"results.jsonl","a") as f: print(json.dumps(r),file=f)
 test("x",texts[:1],"cold")
 for i in texts:
  for m in ("x","icl"):
   for k in (1,2,3): test(m,[i],"warm"+str(k))
 if not e.fast:
  for m in ("x","icl"): test(m,texts[:4],"batch")
