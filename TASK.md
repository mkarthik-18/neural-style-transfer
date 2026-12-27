# Project Task Tracker — StyleForge

[Home](README.md) · [PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Rules](RULES.md) · [Design](DESIGN.md)

**Current milestone:** Local demo and model validation on target machine.  
P0 = portfolio release blocker; P1 = enhancement; P2 = production.

## Foundation
- [x] F-01 Inspect course project and four research references.
- [x] F-02 Create original standalone project, separate core/ML/dev dependencies.
- [x] F-03 Generate two original demo images; exclude course assets and weights.
- [ ] F-04 **P0** Clone repository on target machine and run core web service.

## Backend
- [x] B-01 Same-origin FastAPI and static frontend.
- [x] B-02 Validate image formats/size/pixels, EXIF, transparency, resizing.
- [x] B-03 Bounded streamed requests, header validation, safe errors and security headers.
- [x] B-04 In-memory PNG preview and response metadata, no uploads stored.
- [x] B-05 Model readiness, concurrency guard and error responses.
- [ ] B-06 **P1** Test malformed/chunked inputs and oversized request behavior on target proxy.

## ML
- [x] M-01 Implement AdaIN channel statistics, epsilon and interpolation.
- [x] M-02 Implement normalized VGG encoder and decoder topology, strict tensor loading.
- [x] M-03 Implement padding, crop, automatic CPU/MPS/CUDA selection and lazy inference.
- [x] M-04 Provide local weight import script and optional decoder training with loss history.
- [ ] M-05 **P0** Install PyTorch and verify actual trusted course checkpoint compatibility.
- [ ] M-06 **P0** Run optional math and shape tests with PyTorch installed.
- [ ] M-07 **P0** Generate real outputs at 256/512 px and 25/50/85/100% strength.
- [ ] M-08 **P1** Record quality observations, actual latency/peak memory and failed cases.
- [ ] M-09 **P1** Smoke-train decoder on permitted small datasets; verify finite loss and checkpoint loading.
- [ ] M-10 **P2** Larger training, held-out evaluation and reproducibility report.

## Frontend
- [x] U-01 Responsive creative studio and upload/drag-drop previews.
- [x] U-02 Demo images, intensity/resolution selection, model setup feedback.
- [x] U-03 Render loading/error/result states, compare/download.
- [x] U-04 JS syntax check passed.
- [ ] U-05 **P0** Run desktop/mobile browser tests and inspect all states.
- [ ] U-06 **P0** Capture actual verified screenshots and add them to README.
- [ ] U-07 **P1** Accessibility/keyboard/contrast audit.

## Tests and documentation
- [x] T-01 Core tests: 10 passed, 2 optional PyTorch tests skipped.
- [x] T-02 Add README, PRD, ARCHITECTURE, RULES, DESIGN and TASK.
- [x] T-03 Add four paper references and project provenance; add model-evaluation plan.
- [ ] T-04 **P0** Rerun core plus optional ML tests on target machine.
- [ ] T-05 **P0** Document measured results and actual installation issues.
- [ ] T-06 **P1** Add CI for core checks.

## Deployment and portfolio
- [ ] D-01 **P0** Complete local demo first. Deployment is optional for resume if real execution is demonstrable.
- [ ] D-02 **P1** Deploy with sufficient RAM, model permissions, resource limits and HTTPS if desired.
- [ ] D-03 **P2** Add auth/rate limits, monitoring and resource isolation before public use.
- [ ] P-01 **P0** Prepare actual result comparisons and demo video or screenshot evidence.
- [ ] P-02 **P0** Prepare accurate resume bullets: pretrained AdaIN integration, not personally trained model unless training actually completed.
- [ ] P-03 **P1** Practice explaining VGG, AdaIN, perceptual loss, checkpoint compatibility and performance limits.

## Verification summary

Core API tests exercise actual non-neural PNG preview, validation, status, mock neural API contract, missing weights and render-busy errors. Optional PyTorch model shape/statistics tests were skipped because PyTorch was unavailable. No real checkpoint inference, decoder training, browser rendering, performance benchmark or deployment has been verified yet.
