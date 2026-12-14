import os,json,shutil
os.environ.update(GRADIO_ANALYTICS_ENABLED="False",HF_HUB_OFFLINE="1")
from gradio_client import Client
from pathlib import Path
c=Client("http://127.0.0.1:7865/",verbose=False)
o=Path("output/thai_extra")
o.mkdir(exist_ok=True)
travel=json.loads(next(Path("output/omni_1797268828/metrics.jsonl").open(encoding="utf8")))["text"]
lines=["สวัสดีค่ะ วันนี้อากาศดีมาก เราไปเดินเล่นริมแม่น้ำกันไหมคะ",travel,travel,"สวัสดีค่ะ วันนี้ฉันจะพาทุกคนไปเที่ยวเชียงใหม่ด้วยกันค่ะ"]
for i,line in enumerate(lines):
 a,b,msg=c.predict("EP001","icl","Thai",line,"Auto",[1,.93,1,1][i],api_name="/generate")
 shutil.copyfile(a,o/f"{i}.wav")
 print(i,msg,flush=True)
import torch,soundfile as sf
from scipy.signal import resample_poly
from transformers import WhisperProcessor,WhisperForConditionalGeneration
p=WhisperProcessor.from_pretrained("asr")
m=WhisperForConditionalGeneration.from_pretrained("asr",dtype=torch.float16).to("cuda").eval()
with torch.inference_mode(),(o/"check.txt").open("w",encoding="utf8") as out:
 for i,line in enumerate(lines):
  x,s=sf.read(o/f"{i}.wav")
  a=p(resample_poly(x,2,3),sampling_rate=16000,return_tensors="pt",return_attention_mask=True)
  ids=m.generate(a.input_features.to("cuda",torch.float16),attention_mask=a.attention_mask.to("cuda"),language="th",task="transcribe",num_beams=4,max_new_tokens=160)
  print(i,len(x)/s,line,p.batch_decode(ids,skip_special_tokens=True)[0],sep="\n",file=out,flush=True)
