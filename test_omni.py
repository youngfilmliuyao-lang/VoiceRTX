from dual import Router
import ast,json,time
from pathlib import Path
texts=ast.literal_eval(next(n.value for n in ast.parse(Path("core.py").read_text(encoding="utf8")).body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="texts"))
thai="วันนี้ฉันจะนั่งรถไฟชินคันเซ็นจากโตเกียวไปเกียวโต พอถึงสถานีเกียวโตแล้ว ฉันคิดว่าจะไปเดินเล่นริมแม่น้ำคาโมะก่อนค่ะ"
r=Router()
folder="omni_"+str(int(time.time()))
for key,lang,text in [("th","Thai",thai),texts[2],texts[0],texts[1]]:
 for k in (range(4) if lang=="Thai" else range(1,4)):
  result=r.call("OmniVoice",name="EP001",lang=lang,text=text,seed=42,label=folder+"/"+("cold" if not k else "warm"+str(k))+"_"+key)
  result.update(key=key,k=k,text=text)
  print(result,flush=True)
  with open(Path("output")/folder/"metrics.jsonl","a",encoding="utf8") as f:print(json.dumps(result,ensure_ascii=False),file=f)
r.stop()
