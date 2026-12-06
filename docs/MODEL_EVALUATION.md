# Synthetic quantitative evaluation

The evaluation measures estimates against known synthetic truth. Use no personal or sensitive media. Outputs are generated estimates suitable for an experimental comparison. They carry no forensic evidentiary status. Trained-model scoring remains blocked pending approved trained Safetensors. CPU checkpoint round trips validate compatibility separately. [Provenance decision](MODEL_PROVENANCE.md) · [Compatibility results](MODEL_COMPATIBILITY.md)

## Reproduce fixtures and score

From a trusted checkout with the locked runtime installed, use a fresh private fixture path. The command creates nine deterministic 384×384 PNG input/reference pairs from three geometric patterns and block widths of 8, 16 and 32 pixels. The corrupted region is the centered square with rows and columns `[64, 320)`; each aligned block uses an integer mean. Keep reference files outside the evaluator input directory.

```text
python -m tools.model_evaluation evaluation-fixtures
```

After the provenance blocker is resolved, process `evaluation-fixtures/input` in clean mode in an isolated offline guest. Use a fresh result directory and record the approved generator and detector identifiers and digests. Select the matching `--netG` and preprocessing described in the compatibility guide. Record software revision, dependency versions, model approval references, all CLI flags, threads, CPU, elapsed time, and peak process memory. Run each configuration separately and preserve the original lossless fixtures. If comparing several variants, fix the evaluation settings before looking at their scores.

```text
python -m tools.model_evaluation evaluation-fixtures --results evaluation-results
```

The scorer expects the application's `<fixture>_clean.jpg` names and emits one JSON row per fixture with reference, corrupted-input and result SHA-256 values. It calculates RGB-channel-equivalent MAE, MSE and PSNR over the known region plus MAE outside it. PSNR uses a peak of 255 and JSON null for an exact match. Image shape mismatches fail. The corrupted input is the identity baseline. Report per-image values, median ROI MAE and PSNR for each block width, ROI improvement relative to the baseline, and outside-region error. Count every failed or missing case. A JPEG encode/decode identity control helps quantify compression error outside the region. Baseline-to-model gains can include detection, generator, compositing and compression effects.

Log detector misses and spurious detections separately against the known region if measuring localization. For temporal evaluation, define a separate protocol using deterministic motion and a fixed frame alignment before comparing frame-level errors or temporal consistency. The image scorer does not apply a pixel-identity metric to style transfer because a unique reference stylization is unavailable.

## Scorer smoke test

Fixture generation and scoring completed with nine rows on Linux using a JPEG encode/decode control made directly from each corrupted PNG. For `pattern-0-block-8`, the lossless corrupted baseline had ROI MAE 59.0131 and PSNR 10.0157 dB. Its JPEG control had ROI MAE 58.8358, PSNR 10.1243 dB and outside-ROI MAE 24.0107. This demonstrates why an encoding control matters for these high-frequency color patterns. No trained-model prediction or reconstruction metric was measured.
