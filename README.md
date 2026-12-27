# StyleForge — Neural Style Transfer Studio

An original image-to-image style-transfer web application inspired by the AdaIN research and an AI/ML course project. Upload a content image and a style reference, adjust the transfer intensity and resolution, compare the result, and download a PNG.

## What works

- Responsive, dark creative workspace; drag/drop or file selection.
- Two original procedural sample images for a local demo.
- Image validation, aspect-ratio-preserving resizing, 256/384/512/768 px maximum edge.
- Adjustable strength from 0 to 100%; 0% is an explicitly labeled content-only preview.
- AdaIN inference pipeline using a frozen normalized VGG-19 encoder and learned decoder.
- Before/result comparison, PNG export and render metadata.
- Optional decoder-training script and loss history output.
- Local-only setup, in-memory image processing and no cloud API key.

**Verification:** 10 core tests passed, including PNG generation and validation. Two optional PyTorch tests were skipped in the build environment. Actual checkpoint loading, neural rendering, training, browser walkthrough, performance and deployment are pending target-machine verification. This is not a claim of measured speed or visual quality.

## Quick start on macOS / Linux

Python 3.11 or 3.12 is recommended. Clone the standalone repository and run:

```bash
git clone https://github.com/mkarthik-18/neural-style-transfer.git
cd neural-style-transfer
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn styleforge.main:app --reload
```

Open **http://127.0.0.1:8000**. Frontend and backend are served by the same process. Click **Load demo images**, set strength to 0%, and render a content preview. This validates the web flow without any neural model; it does not pretend to be an AI result.

For Windows PowerShell use `py -3.11 -m venv .venv` and `.venv\Scripts\Activate.ps1` instead.

## Enable actual neural style transfer

Inside the activated environment:

```bash
python -m pip install -r requirements-ml.txt
python -m pip check
python -c "import torch; print(torch.__version__)"
```

### Authorized local checkpoints

The app has a checkpoint-compatible normalized VGG encoder and AdaIN decoder. Model weights are **not included or redistributed**. If you have permission to use the supplied course weights, download these two files directly from the original course repository and put them in the indicated local paths:

| Course file | Local path |
| --- | --- |
| [vgg_normalised.pth (~80 MB)](https://github.com/shradha-khapra/ai-nst-project/blob/main/NST_Code/vgg_normalised.pth) | `weights/vgg_normalised.pth` |
| [decoder_final.pth (~14 MB)](https://github.com/shradha-khapra/ai-nst-project/blob/main/NST_Code/experiment/final_exp/decoder_final.pth) | `weights/decoder_final.pth` |

Alternatively, if the course repo is already available on your computer:

```bash
python -m scripts.import_weights /path/to/ai-nst-project
```

The script copies files locally, not to GitHub. Only use trusted, authorized tensor checkpoints. Verify the filenames exactly. Restart Uvicorn; the status will show that the files are present. The first positive-strength render loads and validates them.

The engine selects CUDA, Apple MPS, or CPU automatically. If your Mac has a device-specific issue, stop the server and run:

```bash
STYLEFORGE_DEVICE=cpu python -m uvicorn styleforge.main:app --reload
```

Use 256 px for the first real render. Upload a content photo and style reference you have rights to use, or use the two original demo illustrations. Set strength to 85%, render, inspect result, compare and download the PNG.

### Optional custom decoder training

Train only with licensed or personally owned images. Supply your own content/style datasets and a trusted frozen encoder, then run:

```bash
python -m scripts.train_decoder --content-dir datasets/content \
  --style-dir datasets/style --size 128 --batch-size 1 --steps 10 \
  --output runs/decoder_smoke.pth
```

This is a training smoke-test command, not a finished model. Increase dataset coverage, size and steps only after successful validation and resource checks. The script writes a tensor checkpoint and JSON loss history; it does **not** train the encoder. To test a trained decoder after evaluation:

```bash
STYLEFORGE_DECODER=runs/decoder_smoke.pth \
  python -m uvicorn styleforge.main:app --reload
```

A separate encoder must remain configured. A few training steps will not yield a high-quality decoder. On Windows, set environment variables with PowerShell `$env:STYLEFORGE_DECODER="runs/decoder_smoke.pth"`.

## Technical overview

```mermaid
flowchart LR
    C["Content image"] --> E["Frozen VGG encoder"]
    S["Style image"] --> E
    E --> A["AdaIN feature statistics"]
    A --> B["Strength interpolation"]
    B --> D["Trained decoder"]
    D --> R["PNG result"]
```

The encoder extracts deep representations. AdaIN aligns per-channel content feature statistics with the style feature statistics. A strength parameter blends transformed features with the original feature map; the decoder reconstructs RGB. The output is cropped back to the resized content dimensions after edge padding to a multiple of eight. Files are kept in memory, not written to a public upload directory.

## Research references

- Huang, X. and Belongie, S. (2017). [Arbitrary Style Transfer in Real-time with Adaptive Instance Normalization](https://arxiv.org/abs/1703.06868). Core AdaIN method and style interpolation.
- Gatys, L. A., Ecker, A. S. and Bethge, M. (2015). [A Neural Algorithm of Artistic Style](https://arxiv.org/abs/1508.06576). Neural content/style representations.
- Johnson, J., Alahi, A. and Fei-Fei, L. (2016). [Perceptual Losses for Real-Time Style Transfer and Super-Resolution](https://arxiv.org/abs/1603.08155). Feature/perceptual loss and feed-forward image transformation.
- Simonyan, K. and Zisserman, A. (2014). [Very Deep Convolutional Networks for Large-Scale Image Recognition](https://arxiv.org/pdf/1409.1556). VGG convolutional feature extractor.

Read [REFERENCES.md](docs/REFERENCES.md) for the research-to-code mapping and source provenance.

## Project documents

| Document | Purpose |
| --- | --- |
| [PRD.md](PRD.md) | Product requirements and acceptance criteria |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System, API and ML design |
| [RULES.md](RULES.md) | Development and security standards |
| [DESIGN.md](DESIGN.md) | UI/UX design system |
| [TASK.md](TASK.md) | Complete task tracker and release gates |
| [MODEL_EVALUATION.md](docs/MODEL_EVALUATION.md) | Model evaluation and limitations |

## Tests and commands

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
node --check web/app.js
```

Core tests do not require PyTorch. Install ML packages and rerun to execute optional AdaIN/shape tests. Then conduct actual checkpoint inference using the demo pair and consented images; record device, dimensions, time and quality observations without inventing accuracy metrics.

## Privacy and deployment

Use localhost for the prototype. Accepted inputs are JPEG/PNG/WebP up to 8 MB and 20 megapixels per image. The API has actual streamed request-size limits, output-size limits, one inference at a time per process and no file persistence. Neither course weights, course photos/artworks nor training data are committed. Public deployment requires resource limits, authentication or abuse controls, proxy timeouts, dependency review and adequate memory. Do not claim real-time performance without measuring it.
