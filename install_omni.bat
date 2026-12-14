@echo off
cd /d "%~dp0"
if not exist omni_env\Scripts\python.exe python -m venv omni_env
env\Scripts\uv pip install --python omni_env\Scripts\python.exe torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128 || exit /b 1
env\Scripts\uv pip install --python omni_env\Scripts\python.exe -r omni-requirements.txt || exit /b 1
env\Scripts\python -c "from huggingface_hub import snapshot_download; snapshot_download('k2-fsa/OmniVoice',revision='3fc979d1cd72492cd679c5ac2611e0d7ac047ba1',local_dir='omni')"
