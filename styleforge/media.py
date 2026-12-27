"""Validate images and preserve aspect ratio. No upload persistence."""
from __future__ import annotations
import base64
import binascii
import io
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 20_000_000
MAX_BASE64 = 4 * ((MAX_FILE_BYTES + 2) // 3)

class MediaError(ValueError):
    pass

def decode_image(encoded: str) -> Image.Image:
    if not isinstance(encoded, str) or len(encoded) > MAX_BASE64:
        raise MediaError("Each image must be 8 MB or smaller.")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise MediaError("Invalid image encoding.") from exc
    if not raw or len(raw) > MAX_FILE_BYTES:
        raise MediaError("Each image must be nonempty and 8 MB or smaller.")
    try:
        with Image.open(io.BytesIO(raw)) as source:
            if source.format not in {"JPEG", "PNG", "WEBP"}:
                raise MediaError("Choose a JPEG, PNG or WebP image.")
            if source.width * source.height > MAX_PIXELS:
                raise MediaError("Image exceeds the 20 megapixel limit.")
            if getattr(source, "is_animated", False):
                raise MediaError("Choose a still image, not an animation.")
            corrected = ImageOps.exif_transpose(source)
            if corrected.mode == "RGBA" or "transparency" in corrected.info:
                rgba = corrected.convert("RGBA")
                background = Image.new("RGBA", rgba.size, "white")
                background.alpha_composite(rgba)
                return background.convert("RGB")
            return corrected.convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise MediaError("Could not read this image. Choose a valid JPEG, PNG or WebP.") from exc

def resize_image(image: Image.Image, max_edge: int) -> Image.Image:
    """Bound the longer side without upscaling or distorting the image."""
    scale = min(1.0, max_edge / max(image.size))
    size = tuple(max(1, round(dim * scale)) for dim in image.size)
    return image.copy() if size == image.size else image.resize(size, Image.Resampling.LANCZOS)

def png_bytes(image: Image.Image) -> bytes:
    out = io.BytesIO()
    image.save(out, format="PNG", optimize=True)
    return out.getvalue()
