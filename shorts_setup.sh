#!/bin/bash
# Gets a fresh cloud (Linux) machine ready to make every kind of Short. Safe to run again: it skips what is there.
#
#     bash shorts_setup.sh          2D maths, history, horror, PS2 look and ball videos, with the narrator
#     bash shorts_setup.sh --3d     also the 3D "In this town" stories (Blender as a Python package, big download)
#
# Then run everything with .venv/bin/python (Python 3.12, because the narrator's spelling tool does not work on 3.13).
set -e
cd "$(dirname "$0")"
export UV_LINK_MODE=copy
command -v uv >/dev/null || pip install -q uv

if ! ldconfig -p | grep -q libEGL.so.1 || ! ldconfig -p | grep -q libGL.so.1 || ! command -v ffmpeg >/dev/null || ! fc-list | grep -q "Liberation Sans"; then
    SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
    $SUDO apt-get update -qq || true
    $SUDO apt-get install -y -qq libegl1 libgl1 libgles2 libgl1-mesa-dri ffmpeg fontconfig fonts-liberation >/dev/null
fi

[ -x .venv/bin/python ] || uv venv -q --python 3.12 .venv
# misaki goes in without its extras: they pull in torch (gigabytes), which is not needed and breaks it
uv pip install -q --python .venv/bin/python -r requirements.txt skia-python kokoro-onnx sherpa-onnx pyworld "setuptools<81" matplotlib numba \
    spacy num2words espeakng-loader phonemizer-fork addict regex \
    "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
uv pip install -q --python .venv/bin/python --no-deps "misaki>=0.9.4"

.venv/bin/python - <<'PY'
import sys
sys.path.insert(0, "audio_tools")
import hear
import make_voice
make_voice.kokoro_download()
hear.ears()
PY

if [ "$1" = "--3d" ]; then
    [ -x .venv-blender/bin/python ] || uv venv -q --python 3.13 .venv-blender
    uv pip install -q --python .venv-blender/bin/python "bpy==5.1.2"
    chmod +x tools/blender_from_pip.py
    .venv/bin/python - <<'PY'
import json, os
p = "settings.json"
s = json.load(open(p if os.path.exists(p) else "settings.example.json", encoding="utf8"))
s["blender"] = os.path.abspath("tools/blender_from_pip.py")
json.dump(s, open(p, "w", encoding="utf8"), indent=2)
PY
fi
echo "READY: use .venv/bin/python"
