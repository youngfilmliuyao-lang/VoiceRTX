@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -Command "$p=Get-CimInstance Win32_Process -Filter ('ProcessId='+[int](Get-Content web.pid)); if($p.CommandLine -match 'webui\.py' -and (Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 7865 -State Listen).OwningProcess -eq $p.ProcessId){Stop-Process -Id $p.ProcessId}"
