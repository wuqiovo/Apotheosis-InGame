"""Pinned inputs shared by CI and the end-user installer. Python 3.11+."""

import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

VERSION = "0.1.0"
UPSTREAM = "04f3eed0d4f9178486d9fdc70e07c06bb6ef4a52"
MANIFEST = "ef473bb3b9c2a11cfcad07e771f970ac8c6546db305e3e96ec43acd84f3bf9f8"
CPYTHON = "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.13.18%2B20261215-"
ENGINE = "https://github.com/StS-Apotheosis/Apotheosis/releases/download/v2.0.0/self_sts_engine-2.0.0-cp311-abi3-"
NUMPY = "https://files.pythonhosted.org/packages/"
PLATFORMS = {
    "linux": {
        "python": (
            CPYTHON + "x86_64-unknown-linux-gnu-install_only.tar.gz",
            "f047c0214cc4e037b2189b0d48be9e499bb51d8342fe981d4584b2e1414f9740",
        ),
        "engine": (
            ENGINE + "manylinux2014_x86_64.manylinux_2_17_x86_64.whl",
            "ad779ab832fb1da4455b4a69c2971abc40a4f5cb68bdc388708ed9d44680b45b",
        ),
        "numpy": (
            NUMPY
            + "d5/7c/4ffcbb7484c0cfb386841ae4d40a63d3ac9dfd07c75f5ca3be5015306bcd/numpy-2.6.0-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl",
            "f70aa880e06c55d07ad9b0575a524204309cbe16e19daf37c15e064e397f4e78",
        ),
    },
    "windows": {
        "python": (
            CPYTHON + "x86_64-pc-windows-msvc-install_only.tar.gz",
            "92289fa6f7d1a60d0f2d16518af4e18061a6a2f9408876ff8b74a7c7e87c212b",
        ),
        "engine": (
            ENGINE + "win_amd64.whl",
            "456af3584cd8596e22053ae443b63d14593b5ab6801656659dafdb730f463762",
        ),
        "numpy": (
            NUMPY
            + "dd/8e/9fadd0a3e0d1b55537c201c2e7381366b1588a4e48f54dd99ae50d856232/numpy-2.6.0-cp313-cp313-win_amd64.whl",
            "7fb5108428ca11eee17d8323ffaa75a9e3b27dcf5a24d59195eaecbbc7a7a6a3",
        ),
    },
    "macos": {
        "python": (
            CPYTHON + "aarch64-apple-darwin-install_only.tar.gz",
            "181427362c2020b901e316118aecf7f1c8960a5cba34981c597e2dde35b01793",
        ),
        "engine": (
            ENGINE + "macosx_11_0_arm64.whl",
            "80eeb964f8311291c8c7e5d61d2b26af66dd904a9e049b652aaff739063c3400",
        ),
        "numpy": (
            NUMPY
            + "66/c1/80487c5b127f52879047a26c33b9a1ccfc1d157fc7f575785a8a37ebaac5/numpy-2.6.0-cp313-cp313-macosx_11_0_arm64.whl",
            "9eeeceb4fb03730bd7358406e5fcb4a8a8d9a4dd132a0aa0ba929bcdff4e4d62",
        ),
    },
}
COMM = (
    "https://github.com/ForgottenArbiter/CommunicationMod/releases/download/v1.2.1/CommunicationMod.jar",
    "12b99249eccfd5245ddb0b6b7575e1a1dfba0ce0ed6fad5bd5bbd4a303897ef5",
)
SOURCE = (
    "https://codeload.github.com/StS-Apotheosis/Apotheosis/zip/" + UPSTREAM,
    MANIFEST,
)
PREFIX = "Apotheosis-" + UPSTREAM + "/"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def manifest(z):
    raw = z.read(PREFIX + "RELEASE.json")
    if hashlib.sha256(raw).hexdigest() != MANIFEST:
        raise ValueError("Unexpected upstream release manifest")
    return json.loads(raw)["files"]


def fetch(cache, name, spec, offline=False):
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / name
    url, want = spec

    def verify(p):
        if spec == SOURCE:
            # GitHub can recompress archives. Verify each used member against the pinned manifest.
            with zipfile.ZipFile(p) as z:
                manifest(z)
        elif digest(p) != want:
            raise ValueError(f"SHA-256 mismatch: {name}")

    if path.exists():
        verify(path)
        return path
    if offline:
        raise FileNotFoundError(f"Offline package missing {name}")
    print("Downloading / 下载:", name, flush=True)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        part = Path(tmp) / "download"
        subprocess.run(
            [
                "curl.exe"
                if shutil.which("curl.exe") and not shutil.which("curl")
                else "curl",
                "-q",
                "-fL",
                "--proto",
                "=https",
                "--retry",
                "3",
                "--connect-timeout",
                "25",
                "--output",
                str(part),
                url,
            ],
            check=True,
        )
        verify(part)
        part.replace(path)
    return path


def unpack_source(path, root):
    with zipfile.ZipFile(path) as z:
        for name, sha in manifest(z).items():
            if not (
                name.startswith(("python/", "models/"))
                or name in ("LICENSE", "NOTICE.md", "mod/SelfStsBridge.jar")
            ):
                continue
            data = z.read(PREFIX + name)
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError("Invalid upstream file: " + name)
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
