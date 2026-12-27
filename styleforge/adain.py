"""Adaptive instance normalization (Huang & Belongie, 2017)."""

def channel_stats(features, epsilon=1e-5):
    """Mean and population standard deviation along spatial dimensions."""
    mean = features.mean(dim=(-2, -1), keepdim=True)
    variance = (features - mean).square().mean(dim=(-2, -1), keepdim=True)
    return mean, (variance + epsilon).sqrt()

def adaptive_normalize(content, style, strength=1.0, epsilon=1e-5):
    """Align per-channel statistics and blend with the original content features."""
    if content.ndim != 4 or style.ndim != 4:
        raise ValueError("Features must have N,C,H,W layout.")
    if content.shape[:2] != style.shape[:2]:
        raise ValueError("Content and style batch/channel dimensions must agree.")
    if not 0.0 <= strength <= 1.0:
        raise ValueError("Style strength must be between zero and one.")
    content_mean, content_std = channel_stats(content, epsilon)
    style_mean, style_std = channel_stats(style, epsilon)
    transferred = (content - content_mean) / content_std * style_std + style_mean
    return content.lerp(transferred, strength)
