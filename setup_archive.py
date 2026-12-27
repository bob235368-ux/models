"""Reliable, resumable downloader for the selected public GGUF archive."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"
DOCS_DIR = ROOT / "docs"
MANIFEST_PATH = ROOT / "manifest.json"

# Deliberate size ladder: same base family, three practical memory tiers.
# Files and repository IDs were checked against the live Hugging Face file listings.
MODELS = [
    {
        "label": "Qwen2.5 32B Instruct Abliterated — flagship",
        "repo": "mradermacher/Qwen2.5-32B-Instruct-abliterated-GGUF",
        "file": "Qwen2.5-32B-Instruct-abliterated.Q4_K_M.gguf",
        "purpose": "Highest-capacity model in this archive; Q4_K_M is the recommended balanced quantization.",
    },
    {
        "label": "Qwen2.5 14B Instruct Abliterated — middle tier",
        "repo": "mradermacher/Qwen2.5-14B-Instruct-abliterated-GGUF",
        "file": "Qwen2.5-14B-Instruct-abliterated.Q4_K_M.gguf",
        "purpose": "Smaller general-purpose alternative when the 32B model is too demanding.",
    },
    {
        "label": "Qwen2.5 7B Instruct Abliterated — lightweight tier",
        "repo": "mradermacher/Qwen2.5-7B-Instruct-abliterated-GGUF",
        "file": "Qwen2.5-7B-Instruct-abliterated.Q4_K_M.gguf",
        "purpose": "Smallest and easiest model in this set to run on modest hardware.",
    },
]

def ensure_dependency():
    if importlib.util.find_spec("huggingface_hub") is None:
        print("Installing the official Hugging Face download library...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "huggingface_hub"])
    from huggingface_hub import HfApi, hf_hub_download
    return HfApi(), hf_hub_download

def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def lfs_sha256(sibling):
    value = getattr(sibling, "lfs", None)
    if isinstance(value, dict):
        candidate = value.get("sha256") or value.get("oid")
    elif value is not None:
        candidate = getattr(value, "sha256", None) or getattr(value, "oid", None)
    else:
        candidate = None
    if candidate:
        candidate = str(candidate).split(":")[-1]
        if len(candidate) == 64 and all(ch in "0123456789abcdefABCDEF" for ch in candidate):
            return candidate
    return None

def write_manifest(entries):
    temporary = MANIFEST_PATH.with_suffix(".json.tmp")
    temporary.write_text(json.dumps({
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "download_client": "huggingface_hub",
        "models": entries,
    }, indent=2), encoding="utf-8")
    os.replace(temporary, MANIFEST_PATH)

def main():
    MODEL_DIR.mkdir(exist_ok=True)
    DOCS_DIR.mkdir(exist_ok=True)
    api, hf_hub_download = ensure_dependency()

    print("\nPortable AI archive setup")
    print("=========================")
    print("Downloads go to:", MODEL_DIR)
    print("The installer does not upload model weights to GitHub.")
    print("A network connection is required for this step.\n")

    # Resolve every repository and exact filename before starting large downloads.
    resolved = []
    for model in MODELS:
        print("Checking:", model["label"])
        info = api.model_info(model["repo"], files_metadata=True)
        matches = [item for item in (info.siblings or []) if item.rfilename == model["file"]]
        if not matches:
            available = [item.rfilename for item in (info.siblings or []) if item.rfilename.lower().endswith(".gguf")]
            raise RuntimeError(
                "The configured file was not found in " + model["repo"] + ".\n"
                "Expected: " + model["file"] + "\n"
                "GGUF files currently listed: " + (", ".join(available[:20]) or "(none)")
            )
        sibling = matches[0]
        size = getattr(sibling, "size", None)
        if not size:
            raise RuntimeError("Hugging Face did not report a file size for " + model["file"])
        resolved.append({
            **model,
            "revision": info.sha,
            "size": int(size),
            "sha256": lfs_sha256(sibling),
        })
        print("  Found exact file; size: %.2f GB; revision: %s" % (size / 1_000_000_000, info.sha))

    total_bytes = sum(item["size"] for item in resolved)
    remaining_bytes = sum(
        item["size"] for item in resolved
        if not (MODEL_DIR / item["file"]).exists()
    )
    free_bytes = shutil.disk_usage(ROOT).free
    # Leave 5 GB for filesystem overhead and user files; don't count completed files twice.
    required = remaining_bytes + 5_000_000_000
    print("\nTotal model payload: %.2f GB" % (total_bytes / 1_000_000_000))
    print("Free space on target drive: %.2f GB" % (free_bytes / 1_000_000_000))
    if free_bytes < required:
        raise RuntimeError(
            "Not enough free space. Need approximately %.2f GB free, including a 5 GB reserve."
            % (required / 1_000_000_000)
        )

    manifest_entries = []
    for index, model in enumerate(resolved, 1):
        destination = MODEL_DIR / model["file"]
        print("\n[%d/%d] %s" % (index, len(resolved), model["label"]))
        if destination.exists():
            actual_size = destination.stat().st_size
            if actual_size != model["size"]:
                raise RuntimeError(
                    "A file already exists but has the wrong size: " + str(destination) +
                    "\nExpected %d bytes; found %d. Rename or remove that file, then run setup again."
                    % (model["size"], actual_size)
                )
            if model["sha256"]:
                print("  Checking SHA-256 of existing file...")
                actual_hash = sha256_file(destination)
                expected_hash = model["sha256"].split(":")[-1]
                if actual_hash.lower() != expected_hash.lower():
                    raise RuntimeError("Existing file failed SHA-256 verification: " + str(destination))
            print("  Existing file has the expected size; keeping it.")
        else:
            print("  Downloading. This may take a long time; do not remove the SD card.")
            hf_hub_download(
                repo_id=model["repo"],
                filename=model["file"],
                revision=model["revision"],
                local_dir=str(MODEL_DIR),
            )
            if not destination.exists() or destination.stat().st_size != model["size"]:
                raise RuntimeError("Downloaded file did not pass the expected-size check: " + str(destination))
            if model["sha256"]:
                print("  Verifying SHA-256...")
                actual_hash = sha256_file(destination)
                expected_hash = model["sha256"].split(":")[-1]
                if actual_hash.lower() != expected_hash.lower():
                    raise RuntimeError("Downloaded file failed SHA-256 verification: " + str(destination))
            print("  File passed available integrity checks.")

        card_path = DOCS_DIR / (model["repo"].replace("/", "__") + "_README.md")
        try:
            hf_hub_download(
                repo_id=model["repo"],
                filename="README.md",
                revision=model["revision"],
                local_dir=str(DOCS_DIR / model["repo"].replace("/", "__")),
            )
            downloaded_card = DOCS_DIR / model["repo"].replace("/", "__") / "README.md"
            if downloaded_card.exists():
                shutil.copy2(downloaded_card, card_path)
        except Exception as exc:
            print("  Note: could not save model card locally:", exc)

        manifest_entries.append({
            "label": model["label"],
            "purpose": model["purpose"],
            "repository": model["repo"],
            "revision": model["revision"],
            "filename": model["file"],
            "bytes": model["size"],
            "sha256": model["sha256"],
            "model_card": "https://huggingface.co/" + model["repo"],
            "license": "Apache-2.0 (verify current upstream card before redistribution)",
        })
        write_manifest(manifest_entries)

    print("\nSUCCESS: all three model files are present and passed the checks available from the Hub.")
    print("Models folder:", MODEL_DIR)
    print("Manifest:", MANIFEST_PATH)
    print("\nImportant: this downloads model weights only. It does not install a chat app or guarantee")
    print("your computer has enough RAM/VRAM to run the 32B or 14B model.")
    print("See README.md for the next step.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled by user. Run setup_windows.bat again to resume.")
        sys.exit(130)
    except Exception as exc:
        print("\nSETUP ERROR:", str(exc))
        print("\nFull traceback:")
        import traceback
        traceback.print_exc()
        print("\nNo verified completed file is deleted. Correct the reported issue and run setup again.")
        sys.exit(1)
