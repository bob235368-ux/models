# Portable AI model archive

This public repository contains archive tools and documentation, not model weights. Download the repository ZIP and extract it onto an exFAT SD card. Install Python 3.9+ to use the scripts. Never redistribute model weights without checking their licenses.

## Storage plan (58 GB, estimates)
- 27B Q4: 16.6 GB
- 14B Q4: 9 GB
- Two 8B Q4: 10 GB
- Future model: 9 GB
- Documentation: 2 GB
- Free: 11.4 GB

## Download models
1. Choose a GGUF Q4_K_M file from a trusted model repository on Hugging Face.
2. Copy the direct download URL and exact filename.
3. Open a terminal in this extracted directory.
4. Run `python download_models.py "URL" "model.gguf" --reserve-gb 10`.
5. Compare the file checksum with a trusted publisher checksum where available.

The downloader supports direct public HTTPS files with a known size. It does not support authentication or resuming downloads. For gated models use the provider's official downloader.

## Verify files
Run `python verify_archive.py models/model.gguf` to record a SHA-256 checksum. Run `python verify_archive.py --check` later to detect changes. A locally recorded checksum does not prove authenticity.

## Run models
Install LM Studio and use its local model import feature to select a GGUF file, or install llama.cpp and consult its current CLI documentation. A typical command is `llama-cli -m models/model.gguf -p "Hello"`. RAM requirements exceed the file size, particularly with long context. Consult each model card for chat templates and hardware requirements.

## Preservation
Record the exact repository, revision, filename, license, model card and checksum in manifest.json. Keep a second copy on another drive. FAT32 cannot store files larger than 4 GiB; exFAT is generally appropriate. This repository is public: do not put secrets or restricted weights here.

## Limitations
This is a starter archive system, not a preloaded model collection. Model selection and licensing have not been independently verified. Scripts have not been tested on your hardware.
