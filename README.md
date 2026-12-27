# Portable offline AI archive

This repository is an installer and documentation package; **GitHub does not host the multi-gigabyte model weights**. The installer fetches them directly from their publishers on Hugging Face.

## What is included

The archive uses one model family at three parameter sizes. This makes the collection useful for preserving a high-capacity option and two progressively lighter alternatives, rather than spending the card on three unrelated models with different prompt formats.

| Model | File | Approx. size | Why it is included |
|---|---|---:|---|
| Qwen2.5 32B Instruct Abliterated | Q4_K_M | 19.9 GB | Flagship / highest capability tier in this collection |
| Qwen2.5 14B Instruct Abliterated | Q4_K_M | 8.99 GB | Middle tier; less demanding than 32B |
| Qwen2.5 7B Instruct Abliterated | Q4_K_M | 4.68 GB | Lightweight option for more modest computers |

Approximate combined payload: **33.6 GB decimal** (actual file sizes and free-space checks are obtained from Hugging Face when the installer runs). The 32B file is Q4_K_M; it is a good quality/size compromise. The smaller files use the same quantization family for a consistent comparison. These are older Qwen2.5 models, not a claim that they are the newest or universally best models available.

## Windows: one-file setup

1. Download the ZIP from the green **Code → Download ZIP** button, or use [this direct ZIP link](https://github.com/bob235368-ux/models/archive/refs/heads/main.zip).
2. Extract the ZIP onto an **exFAT** SD card. FAT32 cannot store individual files larger than 4 GB.
3. Make sure the SD card has at least **40 GB free** before starting. The installer checks actual available space and keeps a 5 GB reserve.
4. Install Python 3.9 or newer if needed: https://www.python.org/downloads/windows/
5. Double-click **setup_windows.bat**.
6. Keep the window open and the computer awake while the models download. A slow connection can take hours.
7. If interrupted, double-click the same file again. The Hugging Face download library supports resuming/caching downloads.

The script checks each exact filename against the live repository listing before downloading. It pins the download to the repository revision it checked, verifies the resulting file size, and verifies SHA-256 when the Hub exposes that hash in file metadata. It writes a manifest and local model cards. Detailed errors and tracebacks are shown instead of being hidden.

## Selected upstream model pages

- [32B model card and files](https://huggingface.co/mradermacher/Qwen2.5-32B-Instruct-abliterated-GGUF)
- [14B model card and files](https://huggingface.co/mradermacher/Qwen2.5-14B-Instruct-abliterated-GGUF)
- [7B model card and files](https://huggingface.co/mradermacher/Qwen2.5-7B-Instruct-abliterated-GGUF)

The model cards describe their origin, quantization and limitations. Abliteration removes refusal behavior; it does not add knowledge or make the model more accurate. These models may produce content the original instruction-tuned models would refuse. Keep that in mind if sharing outputs or making them accessible to others. The model repositories identify Apache-2.0 licensing; check the current upstream model cards and base-model terms before redistribution.

## Important: downloading is not the same as running

This setup downloads and organizes model files. It does **not** install an inference app. After downloading, install a compatible runtime such as [LM Studio](https://lmstudio.ai/) or [llama.cpp](https://github.com/ggml-org/llama.cpp), then import the GGUF files from the `models` folder.

A 32B model generally needs around 20 GB just for its quantized weights plus additional RAM/VRAM for context and runtime overhead. The 14B and 7B models need less. Storage capacity does not tell us whether your PC can run a model; available RAM, GPU/VRAM and processor matter. For portability, keep the models on the SD card but expect best performance from a fast internal SSD and adequate system memory.

## Files and troubleshooting

- `setup_windows.bat`: double-click this on Windows.
- `setup_archive.py`: installer logic.
- `models/`: downloaded GGUF files.
- `docs/`: locally saved model cards.
- `manifest.json`: checked revisions, sizes and available hashes.
- `setup_log.txt`: optional log file if you choose to redirect output.

If setup reports an error, take a screenshot of the full message. Do not delete `.cache` or partial download files before troubleshooting.
