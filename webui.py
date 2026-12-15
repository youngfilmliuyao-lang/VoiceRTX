import socket,webbrowser,sys,os,argparse
_p=argparse.ArgumentParser(add_help=False)
_p.add_argument("--host",default=None)
_p.add_argument("--port",type=int,default=7865)
_p.add_argument("--share",action="store_true")
_p.add_argument("--no-browser",action="store_true")
_args,_=_p.parse_known_args()
_host=_args.host or ("0.0.0.0" if _args.share else "127.0.0.1")
_inbrowser=not (_args.share or _args.no_browser)
if _inbrowser:
 with socket.socket() as sock:
  if sock.connect_ex(("127.0.0.1",_args.port))==0:
   webbrowser.open(f"http://127.0.0.1:{_args.port}")
   sys.exit()
from core import *
import gradio as gr,re
from dual import Router
e=Router()
def names(): return sorted(f.stem for f in V.glob("*.wav"))
def add(name,a,t):
 if not re.fullmatch(r"[\w-]{1,40}",name) or name in names(): raise gr.Error("请填写未使用的名称，仅限文字、数字、下划线和短横线")
 save(name,a,t)
 return gr.Dropdown(choices=names(),value=name)
def remove(name):
 if name=="EP001" or name not in names(): raise gr.Error("基准音色受保护")
 for ext in [".wav",".txt",".x.safetensors",".icl.safetensors",".x.sha256",".icl.sha256"]: (V/(name+ext)).unlink(missing_ok=True)
 e.stop()
 return gr.Dropdown(choices=names(),value="EP001" if "EP001" in names() else next(iter(names()),None))
def status():
 u,m,w=gpu()
 name,total=gpu_info()
 return f"{e.active or '待机'} · {name} · GPU {u:g}% · 显存 {m:g} / {total:g} MiB · {w:g} W"
def generate(name,mode,lang,txt,backend="Auto",speed=1):
 backend="OmniVoice" if lang=="Thai" or backend=="OmniVoice" else "Qwen"
 start=clock()
 if backend=="OmniVoice" and name in names() and not (V/(name+".txt")).read_text(encoding="utf8").strip():
  raise gr.Error("OmniVoice 需要对应录音的逐字稿，请补充后重新导入。")
 lines=[l.strip() for l in txt.splitlines() if l.strip()]
 if not lines or name not in names(): raise gr.Error("请选择音色并填写文案")
 files=[]
 total=duration=0
 for i,l in enumerate(lines):
  try:r=e.call(backend,name=name,mode=mode,lang=lang,text=l,speed=speed)
  except Exception as exc:raise gr.Error(str(exc)) from exc
  files+=r["files"]
  total+=r["time"]
  duration+=r["audio"]
 return files[0],files,f"{backend} · 共 {clock()-start:.2f} 秒（含切换） · 生成 {len(files)} 条 · 推理 {total:.2f} 秒 · 音频 {duration:.2f} 秒 · {duration/total:.2f} 倍实时"
with gr.Blocks(title="本地配音室") as app:
 gr.Markdown("# 本地配音室\n泰语自动使用 OmniVoice（录音＋逐字稿），其他语言默认 Qwen3-TTS。切换时会释放上一模型，首次生成请稍候。")
 stat=gr.Textbox(value=status,interactive=False,label="显卡",every=3)
 with gr.Row():
  voice=gr.Dropdown(names(),value="EP001" if "EP001" in names() else next(iter(names()),None),label="我的音色")
  mode=gr.Radio([("仅音色","x"),("音色与逐字稿","icl")],value="x",label="Qwen 克隆模式")
  lang=gr.Dropdown([("中文","Chinese"),("日语","Japanese"),("英语","English"),("西班牙语","Spanish"),("泰语","Thai"),("韩语","Korean")],value="Japanese",label="语言")
 with gr.Row():
  backend=gr.Radio([("自动","Auto"),("OmniVoice","OmniVoice")],value="Auto",label="模型选择 · 可手动对比其他语言")
  speed=gr.Slider(0.7,1.3,value=1,step=0.05,label="OmniVoice 语速",interactive=False)
 def controls(l,b):
  use=l=="Thai" or b=="OmniVoice"
  return gr.update(interactive=not use),gr.update(interactive=use)
 for control in [lang,backend]:
  control.change(controls,[lang,backend],[mode,speed],queue=False)
 txt=gr.Textbox(lines=5,label="配音文案 · 每行单独导出",value=texts[0][2])
 go=gr.Button("开始配音",variant="primary")
 msg=gr.Textbox(label="本次性能")
 audio=gr.Audio(label="首条试听",type="filepath")
 files=gr.File(label="全部 WAV · 点击下载",file_count="multiple")
 go.click(generate,[voice,mode,lang,txt,backend,speed],[audio,files,msg],concurrency_id="model")
 with gr.Accordion("导入和管理音色",open=False):
  a=gr.Audio(type="filepath",label="参考录音")
  name=gr.Textbox(label="新音色名称")
  t=gr.Textbox(label="录音逐字稿 · OmniVoice 必填")
  gr.Button("保存为新音色").click(add,[name,a,t],voice,concurrency_id="model")
  gr.Button("删除当前音色").click(remove,voice,voice,js="v=>confirm('确认删除该音色？')?v:''",concurrency_id="model")
Path("web.pid").write_text(str(os.getpid()))
app.launch(server_name=_host,server_port=_args.port,share=_args.share,inbrowser=_inbrowser,allowed_paths=[str(O.resolve())])


