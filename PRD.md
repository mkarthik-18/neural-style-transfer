# Product Requirements — StyleForge

[Home](README.md) · [Architecture](ARCHITECTURE.md) · [Rules](RULES.md) · [Design](DESIGN.md) · [Tasks](TASK.md)

## Problem and goal

Creators want to experiment with a photo's visual composition and an arbitrary aesthetic image without recreating it manually. StyleForge provides a controlled local workflow: two images, adjustable transfer strength, output size, visible results, comparison and export.

## Users

- Student learning neural style transfer and computer vision.
- Artist or editor experimenting with content/style combinations using permitted media.
- Developer evaluating model setup, inference, resource usage and reproducibility.

## Requirements

| ID | Priority | Requirement | Acceptance criterion |
| --- | --- | --- | --- |
| FR-01 | P0 | Upload content and reference | JPEG/PNG/WebP selection and drag/drop with preview and name |
| FR-02 | P0 | Validate both images | Reject invalid types, corrupt/oversized files, animation and >20 MP |
| FR-03 | P0 | Strength control | 0-100%, with exact 0% content preview distinctly labeled |
| FR-04 | P0 | Output size | Bound longer edge to 256/384/512/768 without upscaling/distortion |
| FR-05 | P0 | AdaIN neural pipeline | Frozen VGG, feature statistics matching and trained decoder |
| FR-06 | P0 | Model readiness | Clearly report missing dependencies/files; no fake neural output |
| FR-07 | P0 | Result display and export | PNG result, dimensions, mode, timing, side-by-side comparison |
| FR-08 | P0 | Local privacy | No uploads retained; one render per worker; bounded request and output |
| FR-09 | P1 | Demo images | Two original procedural samples available without external links |
| FR-10 | P1 | Training utility | Train decoder with authorized datasets, frozen encoder, loss log and checkpoint |
| FR-11 | P1 | Responsive design | Functional desktop and mobile keyboard-friendly flows |
| FR-12 | P1 | Research documentation | Cite supplied papers, course inspiration and pretrained model provenance |

## User journey

Load the workspace → choose content and style → adjust strength and maximum edge → render → inspect metadata → compare with original → export. If model setup is missing, show instructions and allow honest 0% preview. If inference fails, keep inputs available and explain how to retry.

## Non-functional requirements

- Input file limit 8 MB and 20 MP; actual request limit 24 MB.
- Compute output resolution capped at 768 px longest edge; no public upload directory.
- Local installation without external service or API key.
- Avoid fabricated accuracy, training results or real-time claims.
- Validate real decoder compatibility, performance and quality on the user's machine.

## Out of scope

Video, batch jobs, cloud accounts, public storage, model training from scratch, commercial hosting, unsupported custom checkpoint uploads via browser, claimed production SLA.

## Release gate

Core tests plus real checkpoint smoke test; desktop/mobile browser walkthrough; original assets; truthful README; optional training verification before claiming trained decoder results. See TASK.md.
