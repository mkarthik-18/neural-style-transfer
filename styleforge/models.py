"""Checkpoint-compatible VGG encoder and image decoder.

Architecture follows the published AdaIN approach. No pretrained weight files
are distributed here. A local, trusted encoder and decoder are required.
"""
from __future__ import annotations
from pathlib import Path
import torch
from torch import nn

def conv_block(in_channels, out_channels, activate=True):
    layers = [nn.ReflectionPad2d(1), nn.Conv2d(in_channels, out_channels, 3)]
    if activate:
        layers.append(nn.ReLU(inplace=False))
    return layers

class Encoder(nn.Module):
    """Normalized VGG-19 prefix, returning relu1_1 through relu4_1."""
    taps = (3, 10, 17, 30)
    def __init__(self):
        super().__init__()
        layers = [nn.Conv2d(3, 3, 1)]
        previous = 3
        for level, (width, count) in enumerate(((64, 2), (128, 2), (256, 4), (512, 1))):
            if level:
                layers.append(nn.MaxPool2d(2, stride=2, ceil_mode=True))
            for _ in range(count):
                layers.extend(conv_block(previous, width))
                previous = width
        self.features = nn.Sequential(*layers)
        self.requires_grad_(False)

    def forward(self, image):
        outputs = []
        for index, layer in enumerate(self.features):
            image = layer(image)
            if index in self.taps:
                outputs.append(image)
        return outputs

class Decoder(nn.Module):
    """Learned inverse from relu4_1 features back to an RGB image."""
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            *conv_block(512, 256), nn.Upsample(scale_factor=2, mode="nearest"),
            *conv_block(256, 256), *conv_block(256, 256), *conv_block(256, 256),
            *conv_block(256, 128), nn.Upsample(scale_factor=2, mode="nearest"),
            *conv_block(128, 128), *conv_block(128, 64),
            nn.Upsample(scale_factor=2, mode="nearest"),
            *conv_block(64, 64), *conv_block(64, 3, activate=False),
        )

    def forward(self, x):
        return self.net(x)

def read_state(path: Path):
    # Never deserialize arbitrary Python objects. Only load trusted local tensor files.
    state = torch.load(str(path), map_location="cpu", weights_only=True)
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    if not isinstance(state, dict) or not all(isinstance(v, torch.Tensor) for v in state.values()):
        raise ValueError("Expected a tensor-only state dictionary.")
    return state

def load_encoder(path: Path):
    encoder = Encoder()
    state = read_state(path)
    target = encoder.features.state_dict()
    # Accept bare sequential, features.*, or vgg.* keys; load only the required prefix.
    normalized = {}
    for key, value in state.items():
        for prefix in ("module.", "features.", "vgg."):
            if key.startswith(prefix):
                key = key[len(prefix):]
        if key in target:
            normalized[key] = value
    encoder.features.load_state_dict(normalized, strict=True)
    return encoder.eval()

def load_decoder(path: Path):
    decoder = Decoder()
    state = read_state(path)
    normalized = {}
    for key,value in state.items():
        if key.startswith("module."):
            key=key[7:]
        if key.startswith("net."):
            key=key[4:]
        normalized[key]=value
    decoder.net.load_state_dict(normalized, strict=True)
    return decoder.eval()
