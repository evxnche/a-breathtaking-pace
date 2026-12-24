#!/bin/bash
cd ~; mkdir -p f/{tools,lists,thumbs,stills,clips,raw,speech,out,look,logs,masks,fonts}
( sudo apt-get update -qq; sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg fonts-ebgaramond sox aria2 > /dev/null 2>&1; echo apt done ) &
( pip install -q --break-system-packages faster-whisper soundfile scipy opencv-python-headless numba matplotlib librosa pyloudnorm requests kornia transformers timm einops safetensors accelerate pillow 2>&1 | tail -2; echo pip done ) &
( curl -LsSf https://astral.sh/uv/install.sh | sh > /dev/null 2>&1; echo uv done ) &
wait; ffmpeg -hide_banner -encoders 2>/dev/null | grep -E "nvenc|libx264 |libx265 " ; echo ALLDONE
