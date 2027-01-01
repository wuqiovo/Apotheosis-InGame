"""Install into the enclosing mods directory. Keep live files until checks pass."""

import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assets

DATA = "Apotheosis-InGame.data"
JAR = "Apotheosis-InGame.jar"
COMM = "CommunicationMod.jar"


def merge(source, dest):
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as out:
        for path in (source, HERE / "patch.zip"):
            with zipfile.ZipFile(path) as z:
                for name in z.namelist():
                    content = z.read(name)
                    if name == "ModTheSpire.json":
                        info = json.loads(content)
                        info.update(
                            name="Apotheosis InGame",
                            description="Ironclad and Silent, standard runs. P: autoplay, T: hints, H: controls. Integration "
                            + assets.VERSION,
                        )
                        content = json.dumps(info).encode()
                    out.writestr(name, content)
        for lic in ("LICENSE", "Apotheosis.LICENSE", "Apotheosis.NOTICE.md"):
            out.write(HERE / lic, "META-INF/" + lic)


def dependencies(mods):
    ids = set()
    for jar in mods.glob("*.jar"):
        if jar.name == JAR:
            continue
        try:
            with zipfile.ZipFile(jar) as z:
                mid = json.loads(z.read("ModTheSpire.json").decode("utf-8-sig")).get(
                    "modid"
                )
        except (KeyError, ValueError, zipfile.BadZipFile):
            continue
        if mid == "selfstsbridge":
            raise ValueError(f"Move conflicting bridge outside mods first: {jar}")
        if mid == "CommunicationMod" and assets.digest(jar) != assets.COMM[1]:
            raise ValueError(f"Expected CommunicationMod 1.2.1. Please check {jar}")
        ids.add(mid)
    for mid, filename in (
        ("basemod", "BaseMod.jar"),
        ("ModTheSpire", "ModTheSpire.jar"),
    ):
        if mid not in ids and not any(
            (p / filename).is_file()
            or (p / "workshop/content/646570").is_dir()
            and any((p / "workshop/content/646570").glob("*/" + filename))
            for p in mods.parents
        ):
            print("Please check Steam subscription / 请确认已订阅:", mid)
    if "CommunicationMod" not in ids and (
        (mods / COMM).exists() or (mods / COMM).is_symlink()
    ):
        raise ValueError("Unrecognized CommunicationMod.jar; refusing to overwrite")
    return "CommunicationMod" not in ids


def prepare(stage, need_comm):
    target = (HERE / "target").read_text().strip()

    def get(name, spec):
        return assets.fetch(HERE / "cache", name, spec, (HERE / "offline").exists())

    data = stage / DATA
    data.mkdir()
    shutil.copytree(sys.prefix, data / "python", symlinks=True)
    shutil.copy2(HERE / "connect.py", data)
    for key in ("engine", "numpy"):
        with zipfile.ZipFile(
            get(target + "-" + key + ".whl", assets.PLATFORMS[target][key])
        ) as z:
            z.extractall(data / "vendor")
    assets.unpack_source(get("upstream.zip", assets.SOURCE), data / "upstream")
    merge(data / "upstream/mod/SelfStsBridge.jar", stage / JAR)
    if need_comm:
        shutil.copy2(get(COMM, assets.COMM), stage / COMM)
    python = data / "python" / ("python.exe" if target == "windows" else "bin/python3")
    subprocess.run(
        [str(python), "-I", "-B", "-X", "utf8", str(data / "connect.py"), "--check"],
        check=True,
    )
    (data / "installed.json").write_text(
        json.dumps({"version": assets.VERSION, "sha256": assets.digest(stage / JAR)})
    )


def swap(mods, stage, names):
    backup = stage / "old"
    backup.mkdir()
    moved = []
    try:
        for name in names:
            live = mods / name
            if live.exists():
                live.rename(backup / name)
            moved.append(name)
            if (stage / name).exists():
                (stage / name).rename(live)
    except BaseException:
        for name in reversed(moved):
            if (mods / name).exists():
                (mods / name).rename(stage / name)
            if (backup / name).exists():
                (backup / name).rename(mods / name)
        raise


def main(action):
    mods = HERE.parent
    if mods.name.lower() != "mods" or not (mods.parent / "desktop-1.0.jar").is_file():
        raise ValueError(
            "Extract into the mods folder beside desktop-1.0.jar / 请解压到游戏的 mods 目录"
        )
    if any((mods / n).is_symlink() for n in (JAR, DATA)):
        raise ValueError("Refusing to replace symbolic links")
    if (mods / DATA).exists() or (mods / JAR).exists():
        receipt = json.loads((mods / DATA / "installed.json").read_text())
        if (mods / JAR).exists() and assets.digest(mods / JAR) != receipt["sha256"]:
            raise ValueError("Modified mod JAR; move it outside mods first")
    stage = Path(tempfile.mkdtemp(dir=mods, prefix=".ingame-"))
    try:
        names = [DATA, JAR]
        if action == "install":
            need = dependencies(mods)
            prepare(stage, need)
            if need:
                names.append(COMM)
        elif action != "uninstall":
            raise ValueError(action)
        swap(mods, stage, names)
    except BaseException:
        if not (stage / "old").exists() or not any((stage / "old").iterdir()):
            shutil.rmtree(stage, ignore_errors=True)
        else:
            print("Backup retained:", stage)
        raise
    shutil.rmtree(stage)
    print(
        "Installed / 安装完成: enable BaseMod, CommunicationMod and Apotheosis InGame."
        if action == "install"
        else "Removed / 已卸载. CommunicationMod and logs retained."
    )


if __name__ == "__main__":
    if (
        not (HERE / "target").exists()
        or Path(sys.prefix).parent.parent.resolve() != HERE
    ):
        sys.exit("Use the packaged install or uninstall script.")
    try:
        main(sys.argv[1])
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        sys.exit(f"Setup failed / 操作失败: {error}")
