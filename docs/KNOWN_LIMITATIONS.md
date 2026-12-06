# Known limitations

- CPU architecture forwards and the add-mode evaluator workflow were verified on Linux x86-64 with Python 3.12. Windows, GPU, actual model quality, sustained workloads, preview and full training runs remain unverified. The video generator requires video input.
- No upstream model was verified or converted. The operator needs a licensed, trusted Safetensors producer and digest record. Synthetic weights establish software behavior only.
- The evaluator limits video to 1 GiB, 120 fps, 1080p-equivalent pixels per frame, 300 seconds, 1,800 frames and 384 million decoded pixels per clip. It limits images to 64 MiB compressed and 16 million pixels. Odd video dimensions are rejected. Disk usage still depends on clip content, intermediate representations and free space.
- Routine execution expects private local directories and hard-link-capable output storage. Shared directories subject to concurrent hostile mutation, restricted mounts, network filesystems and FAT/exFAT are outside the supported boundary. Scratch cleanup after forced process termination depends on the OS and may require operator cleanup.
- Existing output names cause a nonzero exit. Batches can finish some files before a conflict and same-stem files can collide. Use fresh output directories. Fixed shared scratch and crash resume were removed.
- Legacy dataset helpers and the C++ prototype are outside the evaluator. Dataset scripts contain historical paths and some write directly into datasets. C++ uses placeholder local build paths. Historical GUI documentation refers to an external binary whose source is absent here.
- App logs are local. Debug mode and native tools can print environment or file information. OpenCV and FFmpeg are native decoders and require ongoing patch review.
