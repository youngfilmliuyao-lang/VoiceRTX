from pathlib import Path
import re,html
folder=Path("output/korean")
text=(folder/"text.txt").read_text(encoding="utf8")
doc=Path("双模型试听.html").read_text(encoding="utf8").split("</style>")[0].replace("双模型试听","韩语试听")+"""</style><h1>EP001 · 韩语试听</h1><p>"""+text+"""</p>中文参考原声<audio controls src="voices/EP001.wav"></audio>"""
log=Path("ko-test.log").read_text(encoding="utf8")
qa=Path("韩语音质核对.md").read_text(encoding="utf8")
report=["# 韩语 · EP001",text,"","Web 接口预热后三次测量的平均值（每组先预热一次，耗时取界面显示的推理秒数，不含启动和切换）。GPU 利用率、整卡显存、功耗为预热后三次采样峰值。","模式|平均耗时 s|平均音频 s|实时倍数|RTF|GPU %|MiB|W","---|---|---|---|---|---|---|---"]
for key,title in [("QwenX","Qwen 仅音色"),("QwenICL","Qwen 音色与逐字稿"),("Omni","OmniVoice 逐字稿")]:
 line=next(l for l in log.splitlines() if l.startswith(key+" ") and "[" in l)
 t,d,s,u,m,w=map(float,re.findall(r"[\d.]+",line))
 report.append(f"{title}|{t:.2f}|{d:.2f}|{s:.2f}|{1/s:.3f}|{u}|{m}|{w}")
 doc+=f"<section><h2>{title} · {s:.2f} 倍实时</h2><article>"
 for n in range(1,4):
  f=folder/f"{key}_{n}_ko.wav"
  score,asr=next(l for l in qa.splitlines() if f.name in l).split("|")[1:]
  doc+=f'<div>第 {n} 次 · 相似度 {score}<audio controls src="{f.as_posix()}"></audio><a href="{f.as_posix()}" download>下载 WAV</a><p>自动识别 · {html.escape(asr)}</p></div>'
 doc+="</article></section>"
Path("韩语试听.html").write_text(doc+"<script>document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()}),true)</script></html>",encoding="utf8")
Path("韩语性能.md").write_text("\n".join(report),encoding="utf8")

