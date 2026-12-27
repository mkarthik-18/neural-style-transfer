# Model evaluation plan

## Goal
Evaluate actual model compatibility, visible content preservation, style characteristics and inference costs, not a made-up accuracy score.

## Target-machine checks

1. Install requirements-ml.txt and confirm PyTorch imports and device availability.
2. Obtain authorized normalized encoder and trained decoder checkpoints; verify tensor load with strict keys. Restart service.
3. Run the optional unit tests; they test feature math and dimensions with random tensors, not image quality.
4. Select different held-out content/style pairs, including portrait/landscape, edges, textural and color references. Use images with permission.
5. Test strength 0, .25, .5, .85, 1.0 and edge 256/512/768 where resources allow. At 0%, source is returned after resize; this is not a neural result.
6. Capture original, style and rendered PNGs. Verify output dimensions, aspect ratio, no NaN/inf artifacts, visible composition and reasonable transfer of style.
7. Record device, model source, versions, input dimensions, total and server render latency, and peak memory using a consistent procedure. Measure cold and warm runs separately.
8. Report qualitative artifacts (smearing, color shift, fine detail loss), limitations and failures. If assessing content/style perceptual losses, report each independently; no universal accuracy metric for arbitrary style transfer.

## Decoder training
Use separately permitted content/style datasets. Smoke-test at 128 px with a small batch, inspect finite loss and output shapes. Save loss history and checkpoint. Train longer only after baseline validation; evaluate withheld pairs. Do not claim personal model training until the script actually runs and a documented checkpoint is produced.

## Current evidence
10 passing core tests, 2 optional ML tests skipped in the build environment. PyTorch and real checkpoints absent. Neural inference, training, browser UI and benchmarks remain unverified.
