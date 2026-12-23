@echo off
cd /d "%~dp0"
set "JUPYTER_RUNTIME_DIR=%CD%\runs\jupyter-runtime"
set "JUPYTER_CONFIG_DIR=%CD%\runs\jupyter-config"
set "JUPYTER_DATA_DIR=%CD%\runs\jupyter-data"
set "JUPYTER_PREFER_ENV_PATH=1"
"runs\jupyter10\Scripts\python.exe" -m jupyterlab --ServerApp.ip=127.0.0.1 --ServerApp.root_dir="%CD%" --LabApp.default_url=/lab/tree/GENESIS-10.ipynb
pause
