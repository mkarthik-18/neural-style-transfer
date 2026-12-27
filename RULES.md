# Development & Security Rules

[Home](README.md) · [PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Design](DESIGN.md) · [Tasks](TASK.md)

## Workflow
- Read PRD, architecture, design and tracker before editing.
- Implement focused changes; add tests for validation or behavior changes.
- Run the core suite and JS syntax check. Run optional model tests and actual checkpoint smoke tests in an ML environment.
- Keep TASK.md truthful: code present is not model or browser verification.
- Credit research, coursework and any licensed assets. Do not claim solo authorship, custom training, accuracy or deployment without evidence.

## Code
- Keep media, math, inference, API and UI separate. Type-check or validate client data at the API boundary.
- Use explicit device selection and no gradient tracking for inference; freeze the encoder during decoder training.
- Preserve aspect ratio, cap compute, reject invalid inputs, and never substitute a fake result when neural inference is unavailable.
- Validate checkpoint key/shape compatibility strictly. Use tensor-only torch.load(weights_only=True) for trusted local files; no browser checkpoint uploads.
- Never log raw image data, full request inputs, or personal image content. Do not return raw validation payloads.
- Keep user-supplied strings out of unsafe HTML; use textContent or safe DOM construction.

## Privacy and security
- Local app, no persisted raw media. Images and results remain in memory for requests.
- Limit each image to 8 MB and 20 MP; restrict still image formats and output resolution. Request stream is bounded at 24 MB.
- Require same-origin mutation header; no open CORS. Use security headers and no-store API responses.
- One neural render per process, reject concurrent render gracefully. Public use requires additional resource/time limits and access controls.
- Do not commit weights, datasets, personal photos, credentials or environment files. Redistribute only assets with permission; weight usage is local and authorized.
- Never claim a privacy/security guarantee without reviewing target infrastructure.

## Definition of done
Relevant tests pass, docs updated, no unintended changed files, real rendering verified where relevant, and known limitations disclosed.
