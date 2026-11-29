"""Runs under ~/tools/kokoro_venv. Reads jobs JSON on stdin: [{text, voice, speed, out}]. Writes WAVs."""
import json, os, sys
import soundfile as sf
from kokoro_onnx import Kokoro

jobs = json.loads(sys.stdin.read())
home = os.environ.get("FS_KOKORO_DIR") or os.path.expanduser("~/tools/kokoro")
k = Kokoro(os.path.join(home, "kokoro-v1.0.onnx"), os.path.join(home, "voices-v1.0.bin"))
for j in jobs:
    lang = "en-gb" if j["voice"][:1] == "b" else "en-us"
    samples, sr = k.create(j["text"], voice=j["voice"], speed=j["speed"], lang=lang)
    sf.write(j["out"], samples, sr)
    print("wrote", j["out"], flush=True)
