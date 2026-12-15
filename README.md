# VoiceRTX 本地配音室

Windows 11 上的中文配音界面，支持中文、日语、英语、西班牙语、泰语和韩语。Qwen3-TTS 与 OmniVoice 使用独立环境，切换时释放显存。泰语自动使用 OmniVoice，其他语言默认使用 Qwen。

## 启动

1. 准备 Python 3.12、支持 BF16 的 NVIDIA 显卡及兼容 CUDA 12.8 的驱动。
2. 首次运行「一键安装.bat」，联网下载依赖和模型。运行「GPU检测.bat」核对环境。
3. 双击「一键启动.bat」，打开 http://127.0.0.1:7865 。在「导入和管理音色」导入获授权的录音和逐字稿。运行基准脚本时请将音色命名为 EP001。
4. 选择语言和模型，每行输入一条文案，点击「开始配音」。输出保存在 output 目录。

详见[使用说明](使用说明.md)。性能报告来自原设备，部分分析脚本引用原测试目录，复测时需调整路径。自动回译另需在 asr 目录放置本地 Whisper small 模型。

## Google Colab 部署

仓库提供开箱即用的 [VoiceRTX_Colab.ipynb](VoiceRTX_Colab.ipynb)，支持 Colab T4（自动启用 FP16）及 L4 / A100（自动启用 BF16）GPU 运行时：

1. 在 Colab 中打开 `VoiceRTX_Colab.ipynb`，选择「代码执行程序 -> 更改运行时类型 -> GPU」。
2. 由于本仓库为私有仓库，建议在 Colab 左侧「🔑 密钥」中添加 `GITHUB_TOKEN`（勾选「笔记本访问权限」），或在克隆单元格提示时粘贴 PAT。
3. 按顺序运行单元格，即可自动配置 `env`（Qwen3-TTS）与 `omni_env`（OmniVoice）双环境、挂载 Google Drive 持久化 `voices/` 与 `output/`，并生成公网 `gradio.live` 访问链接。

## 数据与版本控制

仓库仅收录审核过的源码、启动脚本、依赖清单、说明和性能统计。个人录音、音色库、逐字稿、合成音频、回译、日志、模型及 Python 环境均留在本地。新增源码需在 .gitignore 中明确放行。请勿强制添加私人数据。

模型与第三方软件遵循各自的许可条款。
