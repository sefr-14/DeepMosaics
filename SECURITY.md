# Security policy

Use the locked Python 3.12 CPU environment with reviewed local executables, model files and authorized reference media. Keep inputs, outputs, and temporary storage in user-owned directories and keep the application isolated from network access during processing. Reports should include the exact commit SHA, OS, dependency versions, affected source path, and a description of the observed impact. Share reports privately with the repository owner via an available private reporting channel. Use synthetic examples and remove credentials, paths, and personal media from reports.

Only operator-approved Safetensors state dictionaries are supported. Obtain SHA-256 from a separate trusted provenance record and verify producer, architecture, origin, usage rights, and chain of custody. A digest establishes identity with the approved file. The maintainer must establish trust in that file. Legacy pickle and TorchScript inputs are rejected by the Python evaluator.

Network access is required for initial dependency acquisition and advisory scans. Routine processing uses local files. Native media decoding is within the process trust boundary. For acceptance, review the threat model and keep the test account and filesystem isolated. [Threat model](docs/THREAT_MODEL.md) · [Security audit](docs/SECURITY_AUDIT.md)

The Windows installer uses a separate owned project environment. It discovers prerequisites and reports hashes in read-only preflight. Approve installed tools only after reviewing their provenance. Use the separate online Audit and offline Runtime phases. Treat Windows executable directories and package caches as trusted, and isolate runtime from personal files and networking. [Windows isolation](docs/WINDOWS_ISOLATION.md)

The original trained-model catalogue has no approved Safetensors distribution in the sources reviewed. Use documented, licensed, operator-approved Safetensors and a digest from a trusted provenance channel. Synthetic round-trip results establish loader compatibility with locally produced schemas. [Provenance decision](docs/MODEL_PROVENANCE.md)
