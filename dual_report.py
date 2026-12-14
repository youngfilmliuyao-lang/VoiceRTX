import json,statistics,html
from pathlib import Path
folder=Path("output/omni_1797268828")
q=Path("output/graph_1797267359")
rows=[json.loads(l) for l in (folder/"metrics.jsonl").read_text(encoding="utf8").splitlines()]
cold=rows[0]
doc="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EP001 双模型试听</title>
<style>body{max-width:1050px;margin:auto;background:#f0f5f7;color:#163643;font:16px/1.65 system-ui;padding:4vw}section{background:white;margin:16px 0;padding:24px;border-radius:16px}article{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}audio{width:100%}a{color:#006b67}h2{margin:0}</style>
<h1>EP001 · 双模型试听</h1>原声 · 7.07 秒<audio src="voices/EP001.wav" controls></audio>"""
report=["# EP001 · OmniVoice 实测","RTX 4060 Laptop · CUDA FP16 · 32 步 · 语速 1.0 · 24 kHz · 种子 42 · EP001 逐字稿。每项预热后连续三次，计时含 CUDA 同步，不含切换、提取、写盘。",f"冷启动至首条返回 {cold['wall']:.2f} 秒，含环境导入、加载 {cold['load']:.2f} 秒、参考提取 {cold['prep']:.2f} 秒、首次推理 {cold['time']:.2f} 秒。","", "文案|三次耗时 s|平均 s|音频 s|倍速|RTF|GPU 峰值 %|整卡 MiB|分配 MiB|功耗 W","---|---|---|---|---|---|---|---|---|---"]
for key,title in zip(["th","en","kanji","kana"],["泰语","英语","日语汉字","日语假名"]):
 rs=[r for r in rows if r["key"]==key and r["k"]]
 t=statistics.mean(r["time"] for r in rs)
 a=statistics.mean(r["audio"] for r in rs)
 u,m,w=map(max,zip(*(r["gpuMax"] for r in rs)))
 times=" / ".join("%.3f"%r["time"] for r in rs)
 report.append(f"{title}|{times}|{t:.3f}|{a:.2f}|{a/t:.3f}|{t/a:.3f}|{u}|{m}|{max(r['peakMiB'] for r in rs):.1f}|{w}")
 doc+=f'<section><h2>{title}</h2><p>{html.escape(rs[0]["text"])}</p><article>'
 choices=[("OmniVoice · 逐字稿",Path(rs[0]["files"][0]))]
 if key!="th":choices+=[("Qwen · 逐字稿",q/f"warm1_icl_{key}.wav"),("Qwen · 仅音色",q/f"warm1_x_{key}.wav")]
 for label,f in choices:
  assert f.is_file()
  doc+=f'<div>{label}<audio controls preload="none" src="{f.as_posix()}"></audio><a download href="{f.as_posix()}">下载 WAV</a></div>'
 doc+="</article></section>"
Path("双模型试听.html").write_text(doc+"<script>document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()}),true)</script></html>",encoding="utf8")
Path("OmniVoice性能.md").write_text("\n".join(report),encoding="utf8")
