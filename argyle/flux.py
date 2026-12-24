"""Local FLUX.2 klein (see ~/ai-models/flux-klein). Nothing is uploaded."""
import subprocess, time
from pathlib import Path
AI = Path.home() / "ai-models" / "flux-klein"
def flux(prompt, out, w=1024, h=1024, seed=7, ref=None):
    out = Path(out); out.unlink(missing_ok=True); out.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):   # fails when another program (a game tab, say) is using the 4 GB card
        r = subprocess.run([AI / "sd/sd-cli.exe", "--diffusion-model", AI / "flux-2-klein-4b-Q4_0.gguf", "--vae", AI / "flux2-vae.safetensors", "--llm", AI / "Qwen3-4B-Q4_K_M.gguf", *(["-r", ref] if ref else []),
                            "-p", prompt, "--cfg-scale", "1.0", "--steps", "4", "--sampling-method", "euler", "-W", str(w), "-H", str(h), "--seed", str(seed), "--offload-to-cpu", "--max-vram", "-0.5", "-o", out],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if not r.returncode and out.exists(): return out
        time.sleep(8)
    raise RuntimeError((r.stdout + r.stderr)[-500:])
