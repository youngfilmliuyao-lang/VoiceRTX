from pathlib import Path
import json,html
root=Path("output")
folders=[root/"1797266055",root/"graph_1797267359"]
doc="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EP001 · 多语言试听</title>
<style>body{max-width:1100px;margin:auto;background:#f2f5f8;color:#183040;font:16px/1.65 system-ui;padding:4vw}section{background:white;margin:18px 0;padding:24px;border-radius:18px}h2{margin:0}article{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:15px}audio{width:100%;margin-top:8px}small{color:#496972}a{color:#006f62}</style>
<h1>EP001 · 多语言试听</h1><p>基准原声 · 0.53–7.60 秒</p><audio controls src="voices/EP001.wav"></audio>"""
import ast
texts=ast.literal_eval(next(n.value for n in ast.parse(Path("core.py").read_text(encoding="utf8")).body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="texts"))
for (k,_,t),title in zip(texts,["日语 · 汉字","日语 · 假名","英语","西班牙语","中文"]):
 doc+=f"<section><h2>{title}</h2><p>{html.escape(t)}</p><article>"
 for folder,engine in zip(folders,["官方","加速"]):
  rows=[json.loads(l) for l in (folder/"results.jsonl").read_text().splitlines()]
  for mode,label in [("x","仅音色"),("icl","含逐字稿")]:
   f=folder/f"warm1_{mode}_{k}.wav"
   r=next(r for r in rows if r["files"]==[str(f)])
   doc+=f'<div>{engine} · {label}<audio controls preload="none" src="{f.as_posix()}"></audio><small>音频 {r["audio"]:.2f}s · 耗时 {r["time"]:.2f}s</small>　<a href="{f.as_posix()}" download>WAV</a></div>'
 doc+="</article></section>"
Path("试听.html").write_text(doc+"<script>document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()}),true)</script></html>",encoding="utf8")
