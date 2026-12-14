@echo off
cd /d "%~dp0"
if not exist env\Scripts\python.exe python -m venv env
if not exist env\Scripts\uv.exe env\Scripts\python -m pip install uv
env\Scripts\uv pip install --python env\Scripts\python.exe torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128 || exit /b 1
env\Scripts\uv pip install --python env\Scripts\python.exe -r requirements.txt || exit /b 1
env\Scripts\python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-TTS-12Hz-1.7B-Base',revision='fd4b254389122332181a7c3db7f27e918eec64e3',local_dir='models')" 
if not exist graph\faster_qwen3_tts env\Scripts\uv pip install --python env/Scripts/python.exe --no-deps --target graph faster-qwen3-tts==0.2.6
call install_omni.bat
pause


