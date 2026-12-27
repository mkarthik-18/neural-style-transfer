# UI/UX Design System — StyleForge

[Home](README.md) · [PRD](PRD.md) · [Architecture](ARCHITECTURE.md) · [Rules](RULES.md) · [Tasks](TASK.md)

## Direction

Dark, understated creative studio. Image-first composition, precise controls, restrained lime accent and neutral graphite. Avoid decorative dashboards or unnecessary badges; controls and status should serve the actual workflow.

## Colors (web/style.css)

| Token | Value | Use |
| --- | --- | --- |
| --bg | #141515 | Main background |
| --panel | #1B1D1D | Workspace surfaces |
| --surface | #222424 | Inputs and secondary controls |
| --border | #333737 | Separators |
| --ink | #F1F2ED | Main text |
| --muted | #A0ABA7 | Secondary text |
| --lime | #C4F16F | Primary action, value and model readiness |
| --red | #FFAD9A | Errors |

System sans-serif; 14px main body, 29-48px responsive heading, 17px panel heading. 15px panel radius, 9px buttons, clear focus outline. Avoid color-only status labels. Test contrast and keyboard navigation before release.

## Layout

```text
+------------------------------------------------------+
| StyleForge                            Model status   |
+------------------------------------------------------+
| Make a new visual language.          Load demo pair  |
| Setup instructions if missing checkpoints           |
+-------------------+----------------------------------+
| Inputs            | Result     Compare   Download    |
| Content preview   |                                  |
| Style preview     |        Output image canvas       |
| Style strength    |                                  |
| Max edge          |                                  |
| Transfer style    | Dimensions / mode / device / ms  |
+-------------------+----------------------------------+
| Extract features  | Transfer statistics | Reconstruct|
+------------------------------------------------------+
```

Responsive view: 900px and below narrower columns; 680px and below stack input and result and split comparison vertically. Maintain real clickable targets and no horizontal clipping.

## Interaction states

- Missing images: disabled render; previews prompt upload.
- Missing models: explicit setup instructions; only 0% content preview permitted.
- Ready files: status indicates presence, not successful inference.
- Rendering: disable input controls and show progress indicator.
- Success: result, actual output dimensions/time, neural or non-neural mode, compare/export.
- Failure: explain issue and leave inputs available. No decorative fake output or simulated neural inference.

## Assets and accessibility

Two procedural illustrations are generated locally by scripts/generate_samples.py; they are illustrative test inputs, not actual output. Use meaningful image alt text, native labeled controls, visible focus, live status, and a responsive compare view. Real browser visual/accessibility verification remains pending.
