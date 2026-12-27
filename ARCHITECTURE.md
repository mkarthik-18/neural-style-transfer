# System Architecture — StyleForge

[Home](README.md) · [PRD](PRD.md) · [Rules](RULES.md) · [Design](DESIGN.md) · [Tasks](TASK.md)

## Application components

```mermaid
flowchart LR
    B["Browser studio"] -->|"Base64 JSON"| A["FastAPI"]
    A --> V["Bounded validation and resize"]
    V --> E["Lazy PyTorch engine"]
    E --> W[("Trusted local checkpoints")]
    E --> D["Frozen encoder and decoder"]
    D --> E
    E -->|"PNG, metadata"| A
    A --> B
```

The UI and API share an origin. No database is required; files and results are held in memory. The checkpoints are local and Git-ignored. Original sample JPEGs are static assets.

| File | Responsibility |
| --- | --- |
| styleforge/main.py | API routes, request limits, safe validation errors and security headers |
| styleforge/media.py | Decode allowed image types, pixel/byte limits, EXIF/alpha handling, resizing |
| styleforge/models.py | Normalized VGG prefix, decoder topology and safe local tensor checkpoint loading |
| styleforge/adain.py | Channel statistics and feature interpolation |
| styleforge/engine.py | Lazy model loading, device selection, single-render lock, tensor edge padding, inference |
| web/ | Responsive UI, previews, controls, compare and PNG export |
| scripts/import_weights.py | Copy authorized course files locally |
| scripts/train_decoder.py | Optional decoder-only training and loss logging |
| tests/test_app.py | Core API/media tests and optional PyTorch shape/math tests |

## ML flow

```mermaid
flowchart TD
    C["Content RGB"] --> CP["Bound aspect ratio and pad"]
    S["Style RGB"] --> SP["Bound aspect ratio and pad"]
    CP --> V["Frozen encoder, relu4_1"]
    SP --> V
    V --> AD["Channel-wise statistics alignment"]
    AD --> BL["Blend at alpha"]
    BL --> DE["Decoder"]
    DE --> CL["Clamp RGB, crop padding"]
    CL --> PNG["PNG response"]
```

AdaIN: normalized content features = (content - content mean) / content standard deviation. Multiply by style standard deviation and add style mean. Interpolate with content feature map using alpha in [0,1]. Use epsilon to avoid division by zero. At alpha=0 the API returns a direct resized content preview without calling the model. For alpha>0 it needs trusted trained weights, not random parameters.

Encoder taps: relu1_1, relu2_1, relu3_1, relu4_1. Decoder upsamples three times. The input is padded to a multiple of eight and at least 16 pixels along each dimension, then cropped back to the target content size.

## API

| Endpoint | Method | Response |
| --- | --- | --- |
| / | GET | HTML workspace |
| /health | GET | Liveness JSON |
| /api/status | GET | Dependency and checkpoint presence; not proof of inference |
| /api/transfer | POST | PNG, render mode/device/dimensions/time headers |

`POST /api/transfer` requires X-StyleForge: 1 and base64 strings, strength 0-1 and one allowed max_edge. Errors use 400 (image), 403 (header), 409 (busy), 413 (size), 422 (invalid fields), 503 (model) or 500 (unexpected inference error).

## Decoder training

Frozen VGG maps content/style to feature tensors. AdaIN target drives decoder output. The same frozen encoder measures feature reconstruction loss and per-channel mean/std style losses. Optimize decoder parameters with Adam. Save a tensor-only state dictionary and JSON loss history. Independent evaluation is required; the bundled script has not run in this environment.

## Deployment and limitations

Local Uvicorn process, optional CPU/MPS/CUDA. No external APIs or data services. Do not expose the prototype publicly without authentication/abuse controls, memory budget, rate limits, proxy timeouts, resource isolation and measured latency. Model files are not included and actual compatibility has not yet been tested.
