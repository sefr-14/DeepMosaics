# Model provenance determination

**The original trained models remain blocked for evaluation.** The public sources reviewed did not identify an independently trustworthy Safetensors artifact corresponding to an original DeepMosaics checkpoint. Even an exact architectural match would leave publisher identity, lineage, and rights to use the weights to establish.

| Evidence | Finding |
|---|---|
| Original catalogue, upstream README and release descriptions | Historical checkpoint identifiers and hosted bundle links. Reviewed sources provide no per-checkpoint SHA-256, publisher signature, signed manifest, training data lineage or explicit weight-specific permission covering each named file. |
| Upstream Git tree and releases | A model directory placeholder and six Windows binary archives across three releases. GitHub release asset digest fields were null. No standalone Safetensors release asset was listed. |
| Upstream source license | GPL-3.0 repository license and per-source-file attribution are preserved. Public download availability and repository licensing alone do not establish the rights, training-data permissions or identity of separate historical artifacts. |
| Public discovery | Hugging Face model search for `DeepMosaics`, `clean_face_HD`, and `mosaic_position`, and GitHub repository search for `deepmosaics safetensors`, found no credible Safetensors candidate. This was a bounded public search. |
| Named search results | Hugging Face file metadata lists ONNX graphs in the ONNX project and Core ML packages in the Core ML project. The model cards declare GPL-3.0 and MIT respectively. Their card labels do not establish authorization for original weights, and the current evaluator accepts Safetensors state dictionaries only. |

Reviewed on December 5, 2026 in the reviewer's time zone. The evidence was catalogue, file listings, card metadata and release metadata. No binaries, model payloads, or third-party conversions were downloaded or run. [Upstream license](https://github.com/HypoX64/DeepMosaics/blob/b311aaac319439a0a1e8004b4a64c4222c55f38c/LICENSE) · [Upstream releases API](https://api.github.com/repos/HypoX64/DeepMosaics/releases) · [Hugging Face search](https://huggingface.co/api/models?search=DeepMosaics) · [ONNX listing](https://huggingface.co/api/models/LIGA1998/DeepMosaics-ONNX) · [Core ML listing](https://huggingface.co/api/models/MikiHuang/DeepMosaics-CoreML) · [GitHub public repository search](https://github.com/search?q=deepmosaics+safetensors&type=repositories)

## Evidence needed to revisit

Obtain an operator-approved Safetensors artifact with a documented original model identifier, publisher identity, weight license and use rights, architecture/configuration, original artifact lineage, and a digest vouched for through a trusted independent channel or signed publisher manifest. If the artifact is derived, require documented reproducible lineage from an authenticated original and an authorized trusted producer. Record any unknown training-data rights and review them before use. A checksum created after receiving an untrusted file only fingerprints that file. The application deliberately provides no model download or legacy conversion route. [Loader requirements](MODEL_COMPATIBILITY.md)
