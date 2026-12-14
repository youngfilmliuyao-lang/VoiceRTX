import os,time,shutil,re,threading,subprocess,statistics
from pathlib import Path
os.environ["GRADIO_ANALYTICS_ENABLED"]="False"
from gradio_client import Client
c=Client("http://127.0.0.1:7865/",verbose=False)
text="오늘은 도쿄에서 교토까지 신칸센을 타고 갈 거예요. 교토역에 도착하면 먼저 가모가와 강변을 따라 산책해 볼까 합니다."
folder=Path("output/korean")
folder.mkdir(exist_ok=True)
(folder/"text.txt").write_text(text,encoding="utf8")
for key,mode,model in [("QwenX","x","Auto"),("QwenICL","icl","Auto"),("Omni","icl","OmniVoice")]:
 times=[];dur=[];samples=[]
 done=threading.Event()
 def watch():
  while not done.is_set():
   samples.append(list(map(float,subprocess.check_output(["nvidia-smi","--query-gpu=utilization.gpu,memory.used,power.draw","--format=csv,noheader,nounits"]).decode().strip().split(","))))
   done.wait(.4)
 th=threading.Thread(target=watch,daemon=True)
 for k in range(4):
  if k==1:th.start()
  a,b,msg=c.predict("EP001",mode,"Korean",text,model,1,api_name="/generate")
  print(key,k,msg,flush=True)
  assert msg.startswith("OmniVoice" if model=="OmniVoice" else "Qwen")
  shutil.copyfile(a,folder/f"{key}_{k}_ko.wav")
  if k:
   t,d=map(float,re.findall(r"(?:推理|音频) ([0-9.]+)",msg))
   times.append(t);dur.append(d)
 done.set();th.join()
 print(key,statistics.mean(times),statistics.mean(dur),sum(dur)/sum(times),list(map(max,zip(*samples))),flush=True)
