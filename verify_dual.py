import os,sys,time,json
os.environ["GRADIO_ANALYTICS_ENABLED"]="False"
from gradio_client import Client
from pathlib import Path
c=Client("http://127.0.0.1:7865/",verbose=False)
rows=[json.loads(x) for x in Path(sys.argv[1],"metrics.jsonl").read_text(encoding="utf8").splitlines()]
for lang,key,model in [("English","en","Auto"),("Thai","th","Auto"),("Japanese","kanji","OmniVoice")]:
 t=time.perf_counter()
 text=next(i["text"] for i in rows if i["key"]==key)
 a,b,msg=c.predict("EP001","x",lang,text,model,1,api_name="/generate")
 assert Path(a).is_file() and ("Qwen" if lang=="English" else "OmniVoice") in msg
 print(lang,Path(a).name,msg,round(time.perf_counter()-t,2),flush=True)
