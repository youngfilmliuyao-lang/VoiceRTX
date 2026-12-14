from core import *
from transformers import WhisperProcessor,WhisperForConditionalGeneration
import gc
files=[V/"EP001.wav"]+sorted(Path(sys.argv[1]).glob("*.wav"))+sorted((O/"graph_1797267359").glob("warm1*kanji.wav"))+sorted((O/"graph_1797267359").glob("warm1*en.wav"))+sorted((O/"graph_1797267359").glob("warm1*kana.wav"))
ko=Path(sys.argv[1]).name=="korean"
if ko:files=[V/"EP001.wav"]+sorted(Path(sys.argv[1]).glob("*_ko.wav"))
@torch.inference_mode()
def similarity():
 e=Engine()
 def vec(f):
  x,s=sf.read(f,dtype="float32")
  return e.m.model.extract_speaker_embedding(x,s).float().flatten()
 ref=vec(files[0])
 return [torch.cosine_similarity(vec(f),ref,dim=0).item() for f in files]
scores=similarity()
gc.collect()
torch.cuda.empty_cache()
p=WhisperProcessor.from_pretrained("asr")
m=WhisperForConditionalGeneration.from_pretrained("asr",dtype=torch.float16).to("cuda").eval()
with open("韩语音质核对.md" if ko else "双模型音质核对.md","w",encoding="utf8") as out,torch.inference_mode():
 print("# 本地自动核对\n\nQwen 同模型说话人向量余弦相似度，仅供相对比较。Whisper small 指定语言回译可能有误，不能证明读音、口音或主观听感。\n\n文件|相似度|识别文字\n---|---|---",file=out)
 for f,score in zip(files,scores):
  x,s=sf.read(f)
  lang={"ko":"ko","th":"th","ja":"ja","kanji":"ja","kana":"ja","en":"en","es":"es"}.get(f.stem.split("_")[-1],"zh")
  a=p(resample_poly(x,2,3),sampling_rate=16000,return_tensors="pt").input_features.to("cuda",torch.float16)
  ids=m.generate(a,language=lang,task="transcribe",max_new_tokens=160)
  print(f"{f}|{score:.3f}|{p.batch_decode(ids,skip_special_tokens=True)[0]}",file=out,flush=True)
