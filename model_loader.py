"""Convert only the installed Resemblyzer 0.1.4 bundled model to modern format."""
import base64
import hashlib
import importlib.metadata
import os
from pathlib import Path

def load_encoder():
    import torch
    from resemblyzer import VoiceEncoder

    dist = importlib.metadata.distribution("resemblyzer")
    if dist.version != "0.1.4":
        raise RuntimeError("This fix expects Resemblyzer 0.1.4.")
    record = next((f for f in (dist.files or [])
                   if f.as_posix() == "resemblyzer/pretrained.pt"), None)
    if record is None or record.hash is None or record.hash.mode != "sha256":
        raise RuntimeError("Cannot verify the bundled Resemblyzer model. Reinstall the official package.")
    source = Path(dist.locate_file(record))
    digest = base64.urlsafe_b64encode(hashlib.sha256(source.read_bytes()).digest()).decode().rstrip("=")
    if digest != record.hash.value:
        raise RuntimeError("Bundled model differs from the installed package record. Reinstall the official package.")

    cache_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / ".local" / "share"))) / "NAT"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache = cache_dir / ("encoder-v1-" + digest[:12] + ".pt")
    if not cache.exists():
        # Legacy pickle loading is restricted to the verified installed package model.
        # Only use with Resemblyzer installed from a trusted source.
        checkpoint = torch.load(source, map_location="cpu", weights_only=False)
        state = checkpoint["model_state"]
        if not isinstance(state, dict) or not all(
                isinstance(k, str) and isinstance(v, torch.Tensor) for k, v in state.items()):
            raise RuntimeError("Unexpected bundled model structure.")
        temp = cache.with_suffix(".tmp")
        try:
            torch.save({"model_state": state}, temp)
            torch.load(temp, map_location="cpu", weights_only=True)
            temp.replace(cache)
        finally:
            if temp.exists():
                temp.unlink()
    # Check the local cache with the restricted loader before passing it on.
    torch.load(cache, map_location="cpu", weights_only=True)
    return VoiceEncoder(device="cpu", weights_fpath=cache)
