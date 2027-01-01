"""Compile against small API declarations; package only our own classes."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))
import assets

# These declarations are only for type checking; the JVM resolves them from the game and mods.
STUBS = {
    "com.evacipated.cardcrawl.modthespire.lib.SpirePatch": "@java.lang.annotation.Retention(java.lang.annotation.RetentionPolicy.RUNTIME) "
    "public @interface SpirePatch {String cls(); String method();}",
    "com.megacrit.cardcrawl.core.Settings": "public class Settings { public static boolean isDailyRun,isTrial,isEndless; "
    "public enum GameLanguage {} public static GameLanguage language; }",
    "com.megacrit.cardcrawl.characters.AbstractPlayer": "public abstract class AbstractPlayer {}",
    "com.megacrit.cardcrawl.dungeons.AbstractDungeon": "public class AbstractDungeon {public static com.megacrit.cardcrawl.characters.AbstractPlayer player;}",
    "selfsts.bridge.Advisor": "public class Advisor {public static volatile boolean autoplay;}",
}


def compile_java(out):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        files = [ROOT / "java/InGame.java"]
        for cls, declaration in STUBS.items():
            package, name = cls.rsplit(".", 1)
            file = folder / (name + ".java")
            file.write_text(f"package {package}; {declaration}\n")
            files.append(file)
        subprocess.run(
            [
                os.environ.get("JAVAC", "javac"),
                "--release",
                "8",
                "-parameters",
                "-encoding",
                "UTF-8",
                "-d",
                str(folder),
                *map(str, files),
            ],
            check=True,
        )
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as jar:
            for file in sorted((folder / "io/github/wuqiovo/ingame").glob("*.class")):
                jar.write(file, file.relative_to(folder))


def build(target, edition):
    cache = ROOT / "cache"
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    specs = assets.PLATFORMS[target]
    files = {target + ".tar.gz": specs["python"]}
    if edition == "Full":
        files.update(
            {
                "upstream.zip": assets.SOURCE,
                "CommunicationMod.jar": assets.COMM,
                target + "-engine.whl": specs["engine"],
                target + "-numpy.whl": specs["numpy"],
            }
        )
    for name, spec in files.items():
        assets.fetch(cache, name, spec)
    name = f"Apotheosis-InGame-{assets.VERSION}-{target}-{edition}.zip"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        compile_java(work / "patch.zip")
        for f in [
            "README.md",
            "README_CN.md",
            "LICENSE",
            "THIRD_PARTY_NOTICES.md",
            "Apotheosis.LICENSE",
            "Apotheosis.NOTICE.md",
            "CommunicationMod.LICENSE",
            "python/connect.py",
            "installer/assets.py",
            "installer/install.py",
        ]:
            shutil.copy2(ROOT / f, work / Path(f).name)
        (work / "target").write_text(target)
        if edition == "Full":
            (work / "offline").touch()
        ext = {"linux": "sh", "windows": "bat", "macos": "command"}[target]
        for action in ("install", "uninstall"):
            template = (
                ROOT
                / "installer"
                / ("bootstrap.bat" if ext == "bat" else "bootstrap.sh")
            )
            script = (
                template.read_text()
                .replace("@ACTION@", action)
                .replace("@PLATFORM@", target)
                .replace("@SHA@", specs["python"][1])
            )
            dest = work / (action + "." + ext)
            dest.write_bytes(
                script.replace("\n", "\r\n" if ext == "bat" else "\n").encode()
            )
            dest.chmod(0o755)
        with zipfile.ZipFile(dist / name, "w") as z:
            for f in sorted(work.iterdir()):
                z.write(f, "Apotheosis-InGame/" + f.name, zipfile.ZIP_DEFLATED)
            for item in files:
                z.write(cache / item, "Apotheosis-InGame/cache/" + item)
    print(name, assets.digest(dist / name))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("target", choices=assets.PLATFORMS)
    ap.add_argument("edition", choices=["Lite", "Full"])
    args = ap.parse_args()
    build(args.target, args.edition)
