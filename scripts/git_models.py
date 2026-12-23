#!/usr/bin/env python3
"""Package, verify and restore the exact local model files for a Git LFS clone."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("models/artifacts_manifest.json")
ARTIFACTS = Path("models/artifacts")
PART_BYTES = 1_000_000_000
BUFFER_BYTES = 8 * 1024 * 1024
HUB = Path(".cache/huggingface/hub")
MODELS = [
    {
        "model_id": "Qwen/Qwen3.5-4B",
        "repository": "unsloth/Qwen3.5-4B-GGUF",
        "revision": "16e0b78fbcd71f5624ada4b3b803c6302c1b8224",
        "purpose": "Local generation, GGUF Q4_K_M",
        "weights_available": True,
        "path": "models/Qwen3.5-4B-Q4_K_M.gguf",
    },
    {
        "model_id": "google/embeddinggemma-2",
        "revision": "914f7f89142e33e77833254d9c9b90c3cef7303b",
        "purpose": "Local embedding and semantic retrieval",
        "weights_available": True,
    },
    {
        "model_id": "jinaai/jina-reranker-v3.5",
        "revision": "e8a93f33f0b22108f8c2364f8484ce3422552fbc",
        "purpose": "Local reranking",
        "weights_available": True,
    },
    {
        "model_id": "Qwen/Qwen3.8-27B",
        "revision": "1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0",
        "purpose": "Legacy endpoint tokenizer and configuration",
        "weights_available": False,
    },
]


def checked_path(root: Path, relative: str) -> Path:
    path = root / relative
    if Path(relative).is_absolute() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes project directory: {relative}")
    return path


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pack(root: Path) -> None:
    files = []
    for model in MODELS:
        if "path" in model:
            files.append(Path(model["path"]))
            continue
        cache = HUB / ("models--" + model["model_id"].replace("/", "--"))
        snapshot = root / cache / "snapshots" / model["revision"]
        if not snapshot.is_dir():
            raise FileNotFoundError(snapshot)
        files.extend(sorted(p.relative_to(root) for p in snapshot.rglob("*") if p.is_file()))
        refs = root / cache / "refs"
        if refs.is_dir():
            files.extend(sorted(p.relative_to(root) for p in refs.rglob("*") if p.is_file()))

    records = []
    for relative in files:
        source = checked_path(root, str(relative))
        size = source.stat().st_size
        destination = ARTIFACTS / relative.relative_to(".cache" if relative.parts[0] == ".cache" else "models")
        parts = []
        full_hash = hashlib.sha256()
        with source.open("rb") as stream:
            remaining = size
            number = 0
            while remaining or number == 0:
                number += 1
                stored = Path(f"{destination}.part{number:03}") if size > PART_BYTES else destination
                target = checked_path(root, str(stored))
                target.parent.mkdir(parents=True, exist_ok=True)
                part_hash = hashlib.sha256()
                part_size = min(remaining, PART_BYTES)
                with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as output:
                    temporary = Path(output.name)
                    try:
                        left = part_size
                        while left:
                            block = stream.read(min(left, BUFFER_BYTES))
                            if not block:
                                raise ValueError(f"Source changed while packing: {relative}")
                            output.write(block)
                            full_hash.update(block)
                            part_hash.update(block)
                            left -= len(block)
                        output.close()
                        temporary.replace(target)
                    finally:
                        temporary.unlink(missing_ok=True)
                parts.append({"path": stored.as_posix(), "bytes": part_size, "sha256": part_hash.hexdigest()})
                remaining -= part_size
            if stream.read(1):
                raise ValueError(f"Source changed while packing: {relative}")
        records.append({"destination": relative.as_posix(), "bytes": size,
                        "sha256": full_hash.hexdigest(), "parts": parts})

    manifest = {"schema_version": 1, "part_bytes": PART_BYTES, "models": MODELS,
                "remote_generation": {"model_id": "moonshotai/kimi-k3.1-pro", "provider": "NVIDIA Build",
                                      "weights_available": False, "client": "src/generation/kimi_client.py"},
                "files": records}
    target = root / MANIFEST
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)
    print(f"Packaged {len(records)} files, {sum(r['bytes'] for r in records):,} bytes")


def restore_or_verify(root: Path, *, restore: bool) -> None:
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    if manifest["schema_version"] != 1:
        raise ValueError("Unsupported model archive manifest")
    for record in manifest["files"]:
        target = checked_path(root, record["destination"])
        if restore and target.exists():
            if target.stat().st_size != record["bytes"] or digest(target) != record["sha256"]:
                raise ValueError(f"Existing model differs from archive: {record['destination']}")
            continue
        full_hash = hashlib.sha256()
        total = 0
        temporary = None
        output = None
        try:
            if restore:
                target.parent.mkdir(parents=True, exist_ok=True)
                output = tempfile.NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False)
                temporary = Path(output.name)
            for part in record["parts"]:
                source = checked_path(root, part["path"])
                if source.stat().st_size != part["bytes"]:
                    raise ValueError(f"Missing LFS data or incorrect part size: {part['path']}. Run git lfs pull.")
                part_hash = hashlib.sha256()
                with source.open("rb") as stream:
                    for block in iter(lambda: stream.read(BUFFER_BYTES), b""):
                        full_hash.update(block)
                        part_hash.update(block)
                        total += len(block)
                        if output:
                            output.write(block)
                if part_hash.hexdigest() != part["sha256"]:
                    raise ValueError(f"Model part SHA-256 mismatch: {part['path']}")
            if total != record["bytes"] or full_hash.hexdigest() != record["sha256"]:
                raise ValueError(f"Model SHA-256 mismatch: {record['destination']}")
            if output:
                output.close()
                temporary.replace(target)
        finally:
            if output:
                output.close()
            if temporary:
                temporary.unlink(missing_ok=True)
    action = "Restored" if restore else "Verified"
    print(f"{action} {len(manifest['files'])} model files with SHA-256")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["pack", "restore", "verify"])
    args = parser.parse_args()
    if args.command == "pack":
        pack(ROOT)
    else:
        restore_or_verify(ROOT, restore=args.command == "restore")


if __name__ == "__main__":
    main()
