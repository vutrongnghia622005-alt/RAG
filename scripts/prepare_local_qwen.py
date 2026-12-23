#!/usr/bin/env python3
"""Download and verify the selected GGUF; pin local Docker images for repeatable runs."""

import hashlib
import json
import subprocess
from pathlib import Path


MODEL = "Qwen3.5-4B-Q4_K_M.gguf"
REVISION = "16e0b78fbcd71f5624ada4b3b803c6302c1b8224"
SHA256 = "00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4"


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    models = Path("models")
    models.mkdir(exist_ok=True)
    target = models / MODEL
    if not target.exists():
        temporary = models / (MODEL + ".part")
        subprocess.run(["curl", "-fL", "--retry", "2", "-o", str(temporary),
                        f"https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/resolve/{REVISION}/{MODEL}"], check=True)
        if digest(temporary) != SHA256:
            raise ValueError("GGUF SHA-256 mismatch; partial file was not promoted")
        temporary.replace(target)
    if digest(target) != SHA256:
        raise ValueError("Existing GGUF SHA-256 mismatch; refusing to start")
    image = "ghcr.io/ggml-org/llama.cpp:server"
    subprocess.run(["docker", "pull", "--platform", "linux/amd64", image], check=True)
    server = json.loads(subprocess.check_output(["docker", "image", "inspect", image]))[0]
    application = json.loads(subprocess.check_output([
        "docker", "image", "inspect", "legal-embeddinggemma2:cv02"]))[0]
    pinned_image = next(value for value in server["RepoDigests"] if value.startswith("ghcr.io/ggml-org/llama.cpp@"))
    manifest = {"model_id": "Qwen/Qwen3.5-4B", "api_alias": "legal-qwen35-4b-q4",
                "gguf_repository": "unsloth/Qwen3.5-4B-GGUF", "gguf_revision": REVISION,
                "gguf_file": str(target), "gguf_sha256": SHA256, "gguf_bytes": target.stat().st_size,
                "server_image": pinned_image, "server_image_id": server["Id"],
                "application_image": "legal-embeddinggemma2:cv02", "application_image_id": application["Id"],
                "platform": "linux/amd64", "context_tokens": 8192, "output_tokens": 384,
                "safety_tokens": 64, "cpu_threads": 4, "parallel": 1,
                "detailed_output_tokens_max": 4096, "skip_chat_parsing": True,
                "thinking": False, "network": "legal-rag-local", "internal": True}
    (models / "local_qwen35_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (models / "local_qwen35.env").write_text(
        f"LLAMA_SERVER_IMAGE={pinned_image}\nAPPLICATION_IMAGE={application['Id']}\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
