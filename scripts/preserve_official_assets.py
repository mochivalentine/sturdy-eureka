#!/usr/bin/env python3
"""Reinject the official release's optional shader runtime and GPU driver."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ABI = "arm64-v8a"
LIBS = ("librashader.so", "libc++_shared.so")
META = "assets/gpu_driver/meta.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def extract(apk, directory):
    directory.mkdir(parents=True, exist_ok=True)
    runtime = directory / "shader-runtime" / ABI
    runtime.mkdir(parents=True, exist_ok=True)
    hashes = {}
    with ZipFile(apk) as z:
        for name in LIBS:
            path = f"lib/{ABI}/{name}"
            data = z.read(path)
            (runtime / name).write_bytes(data)
            hashes[path] = sha(data)
        meta = json.loads(z.read(META))
        library = meta["libraryName"]
        if not isinstance(library, str) or "/" in library or not library.endswith(".so"):
            raise ValueError("Invalid official GPU driver library name")
        path = f"lib/{ABI}/{library}"
        data = z.read(path)
        hashes[path] = sha(data)
        with ZipFile(directory / "gpu-driver.zip", "w", ZIP_DEFLATED) as out:
            out.writestr("meta.json", json.dumps(meta))
            out.writestr(library, data)
    (directory / "expected-asset-hashes.json").write_text(json.dumps(hashes, indent=2) + "\n")
    print("Preserved:", *hashes, sep="\n")


def verify(apk, directory):
    hashes = json.loads((directory / "expected-asset-hashes.json").read_text())
    with ZipFile(apk) as z:
        for path, expected in hashes.items():
            if sha(z.read(path)) != expected:
                raise ValueError(f"Official component changed: {path}")
        meta = json.loads(z.read(META))
        with ZipFile(directory / "gpu-driver.zip") as driver:
            if meta != json.loads(driver.read("meta.json")):
                raise ValueError("GPU driver metadata differs from official APK")
        if not any(path.startswith(f"lib/{ABI}/") and path.endswith("libcitra-android.so")
                   for path in z.namelist()):
            raise ValueError("Missing ARM64 emulator library")
    print("Verified official shader runtime and GPU driver byte-for-byte.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("extract", "verify"))
    p.add_argument("apk", type=Path)
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    (extract if a.mode == "extract" else verify)(a.apk, a.directory)
