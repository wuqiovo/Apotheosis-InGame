"""Exercise packaged launchers and loading real networks without game assets."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


def test(target):
    archive = next(Path("dist").glob(f"*-{target}-Full.zip"))
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp) / "爬塔 AI"
        mods = game / "mods"
        with zipfile.ZipFile(archive) as z:
            z.extractall(mods)
        (game / "desktop-1.0.jar").touch()
        save = game / "saves" / "test"
        save.parent.mkdir()
        save.write_bytes(b"untouched")
        folder = mods / "Apotheosis-InGame"
        jar = mods / "Apotheosis-InGame.jar"
        data = mods / "Apotheosis-InGame.data"

        def run(action, ok=True):
            cmd = {
                "linux": ["sh", action + ".sh"],
                "macos": ["sh", action + ".command"],
                "windows": ["cmd", "/c", action + ".bat"],
            }[target]
            rc = subprocess.run(
                cmd, cwd=folder, env=dict(os.environ, CI="true")
            ).returncode
            assert (rc == 0) == ok, (cmd, rc)
            assert save.read_bytes() == b"untouched"

        run("install")
        with zipfile.ZipFile(jar) as z:
            cls = z.read("io/github/wuqiovo/ingame/InGame.class")
            assert cls[6:8] == b"\0\x34"
            assert not any(n.startswith("com/megacrit/") for n in z.namelist())
        assert (data / "fields.json").stat().st_size
        run("install")
        original = jar.read_bytes()
        (folder / "cache" / f"{target}-engine.whl").write_bytes(b"bad")
        run("install", ok=False)
        assert jar.read_bytes() == original and data.is_dir()
        run("uninstall")
        assert not jar.exists() and not data.exists()
        assert (mods / "CommunicationMod.jar").is_file()


if __name__ == "__main__":
    test(sys.argv[1])
