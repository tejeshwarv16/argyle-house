import sys, tempfile, os
from pathlib import Path
import numpy as np
from PIL import Image
from flux import flux
D = Path(__file__).parent / "tex"
S = {"sky_day": "Wide panoramic photograph of a bright summer afternoon sky, soft white cumulus clouds scattered over clear blue, hazy pale blue towards the bottom. Only sky, no ground, no horizon line, no trees, no sun disc",
     "sky_gold": "Wide panoramic photograph of a golden hour evening sky just before sunset, warm peach and apricot glow at the bottom fading up to soft blue, thin lit clouds. Only sky, no ground, no horizon line, no trees, no sun disc"}
for n, p in S.items():
    a = np.asarray(Image.open(flux(p, Path(tempfile.gettempdir()) / f"sky-{os.getpid()}.png", 1536, 640)).convert("RGB"), float); k = 260; t = np.linspace(0, 1, k)[None, :, None]; t = t*t*(3 - 2*t); w = a.shape[1]
    a = np.concatenate([a[:, w - k:]*(1 - t) + a[:, :k]*t, a[:, k:w - k]], 1); Image.fromarray(a.astype("uint8")).resize((2048, 768), Image.LANCZOS).save(D / f"{n}.jpg", quality=90); print(n)
