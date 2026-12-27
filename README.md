# Portable offline AI archive

This repository contains an installer, not the model weights. Extract the ZIP directly to an **exFAT** SD card (FAT32 cannot hold these files). Keep at least 5 GB extra free. Use a second drive as a backup.

## One-file setup

1. Download [the repository ZIP](https://github.com/bob235368-ux/models/archive/refs/heads/main.zip) and extract it to your SD card.
2. Install Python 3.9 or newer from https://www.python.org/downloads/ if not already installed.
3. On Windows, double-click `setup_windows.bat`. On macOS/Linux run `sh setup_mac_linux.sh` in Terminal.
4. Wait for all downloads and SHA-256 verification to finish. Run the same file again to resume an interrupted download.

The installer downloads three Q4_K_M GGUF files (about 32 GB total): Qwen2.5 32B, 14B and 7B abliterated versions. It obtains the current publisher revision, file size and LFS SHA-256 from Hugging Face, downloads that pinned revision, verifies the bytes, and saves model cards and a manifest. The hashes prove consistency with the selected publisher's metadata, not that the publisher is trustworthy. The selection replaces earlier unverified model recommendations. Check the linked model cards and licenses before redistribution.

## Offline use

Once complete, no internet is needed to access the files. Install a compatible runtime separately (e.g. LM Studio or llama.cpp) before going offline. Import the GGUF files from the models folder. A large model needs substantial RAM and may not run on your computer; storage capacity alone does not determine compatibility. This installer does not install a runtime. Do not eject the card during downloads.
