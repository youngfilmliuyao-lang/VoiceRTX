from pathlib import Path
import json,statistics,collections
out=["# 本地配音实测","RTX 4060 Laptop 8188 MiB · 621.47 · Ryzen 7 8845H · 32 GB · Python 3.12.10 · PyTorch 2.8.0+cu128 · BF16 SDPA · Qwen3-TTS 1.7B Base",
"EP001 0.53–7.60 s，24 kHz 单声道。x 为仅音色，icl 含逐字稿。固定随机种子 42。耗时含生成与解码，排除模型加载、提示提取和写盘。速度为总音频秒数除以总耗时，亦即每秒生成的音频秒数。GPU 数据为定时采样峰值，显存为整卡及 PyTorch 分配峰值。"]
for f in sorted(Path("output").glob("*/results.jsonl")):
 rows=[json.loads(l) for l in f.read_text().splitlines()]
 if not rows:continue
 out.extend(["","## "+f.parent.name,f"模型加载 {rows[0]['load']:.3f} 秒，第一次音色提取 {rows[0]['prep']:.3f} 秒。","","项目|次数|平均耗时 s|平均音频 s|倍速|RTF|GPU %|整卡 MiB|Torch MiB|W","---|---|---|---|---|---|---|---|---|---"])
 groups=collections.defaultdict(list)
 for r in rows:
  k=Path(r["files"][0]).stem
  groups[k[6:] if k.startswith("warm") else k].append(r)
 for k,rs in groups.items():
  a,t=[statistics.mean(i[h] for i in rs) for h in ["audio","time"]]
  u,m,w=[max(x) for x in zip(*(i["gpuMax"] or [0]*3 for i in rs))]
  out.append(f"{k}|{len(rs)}|{t:.3f}|{a:.3f}|{a/t:.3f}|{t/a:.3f}|{u}|{m}|{max(i['peakMiB'] for i in rs):.1f}|{w}")
Path("性能测试报告.md").write_text("\n".join(out),encoding="utf8")
