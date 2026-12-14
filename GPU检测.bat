@echo off
cd /d "%~dp0"
nvidia-smi
env\Scripts\python -c "import torch;print(torch.__version__,torch.version.cuda,torch.cuda.is_available(),torch.cuda.get_device_name(),torch.cuda.mem_get_info(),torch.cuda.is_bf16_supported())"
pause
