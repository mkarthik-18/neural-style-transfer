"""Lazy, bounded inference. Optional dependencies never block serving the UI."""
from __future__ import annotations
from pathlib import Path
import importlib.util
import os
import threading
from .media import resize_image

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = ROOT / "weights"
class EngineUnavailable(RuntimeError):
    pass

class EngineBusy(RuntimeError):
    pass

def checkpoint_paths():
    return (
        Path(os.environ.get("STYLEFORGE_ENCODER", str(WEIGHTS / "vgg_normalised.pth"))),
        Path(os.environ.get("STYLEFORGE_DECODER", str(WEIGHTS / "decoder_final.pth"))),
    )

def status():
    paths = checkpoint_paths()
    dependencies = all(importlib.util.find_spec(name) is not None for name in ("torch", "numpy"))
    files = [path.is_file() for path in paths]
    return {"dependencies": dependencies, "encoder_present": files[0], "decoder_present": files[1],
            "configured": dependencies and all(files),
            "message": "Checkpoints found; first render loads and validates them." if dependencies and all(files)
            else "Install ML dependencies and add encoder/decoder checkpoints."}

def choose_device(torch):
    requested = os.environ.get("STYLEFORGE_DEVICE", "auto").lower()
    if requested not in {"auto","cpu","cuda","mps"}:
        raise EngineUnavailable("STYLEFORGE_DEVICE must be auto, cpu, cuda or mps.")
    available = {"cpu": True, "cuda": torch.cuda.is_available(),
                 "mps": hasattr(torch.backends,"mps") and torch.backends.mps.is_available()}
    if requested != "auto":
        if not available[requested]:
            raise EngineUnavailable(f"The configured {requested} device is unavailable.")
        return torch.device(requested)
    return torch.device(next(kind for kind in ("cuda","mps","cpu") if available[kind]))

def tensor_image(image, torch, device):
    import numpy as np
    arr = np.asarray(image, dtype=np.float32) / 255.0
    h,w=arr.shape[:2]
    target_h=max(16,((h+7)//8)*8)
    target_w=max(16,((w+7)//8)*8)
    arr=np.pad(arr,((0,target_h-h),(0,target_w-w),(0,0)),mode="edge")
    return torch.from_numpy(arr).permute(2,0,1).unsqueeze(0).to(device)

class StyleEngine:
    def __init__(self):
        self._lock = threading.Lock()
        self._models = None

    def _initialize(self):
        if self._models is not None:
            return self._models
        if not status()["configured"]:
            raise EngineUnavailable("Install requirements-ml.txt and place the authorized weights in weights/.")
        try:
            import torch
            from .models import load_encoder, load_decoder
            device = choose_device(torch)
            encoder_path,decoder_path = checkpoint_paths()
            encoder = load_encoder(encoder_path).to(device).eval()
            decoder = load_decoder(decoder_path).to(device).eval()
        except EngineUnavailable:
            raise
        except Exception as exc:
            raise EngineUnavailable("Could not load the model checkpoints. Verify trusted tensor files and device configuration.") from exc
        self._models = torch, device, encoder, decoder
        return self._models

    def render(self, content, style, strength, max_edge):
        content = resize_image(content, max_edge)
        if strength == 0:
            return content, "content-preview", "none"
        if not self._lock.acquire(blocking=False):
            raise EngineBusy("A render is already running. Try again shortly.")
        try:
            torch, device, encoder, decoder = self._initialize()
            import numpy as np
            from PIL import Image
            from .adain import adaptive_normalize
            style = resize_image(style, max_edge)
            with torch.inference_mode():
                source = tensor_image(content, torch, device)
                reference = tensor_image(style, torch, device)
                result = decoder(adaptive_normalize(encoder(source)[-1], encoder(reference)[-1], strength))
                if not bool(torch.isfinite(result).all().item()):
                    raise RuntimeError("Model returned non-finite output.")
                result = result[0, :, :content.height, :content.width].clamp(0,1).permute(1,2,0)
                pixels = (result.cpu().numpy() * 255).round().astype(np.uint8)
            return Image.fromarray(pixels, "RGB"), "adain", str(device)
        finally:
            self._lock.release()

engine = StyleEngine()
