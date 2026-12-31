"""Find PineconeMC / Prism instances and copy one into the launcher."""

from __future__ import annotations

import json
import os
import re
import shutil
import stat
import tempfile
import sys
from pathlib import Path

from netlauncher import localpacks
from netlauncher.author import new_pack_id
from netlauncher.i18n import t
from netlauncher.paths import Layout

LAUNCHER_DIRS = ("ElyPrismLauncher", "PrismLauncher")
SKIP = {"logs", "crash-reports", "downloads", "telemetry", ".cache", ".net"}
LOADER_UIDS = {"net.neoforged": "neoforge", "net.fabricmc.fabric-loader": "fabric",
               "net.minecraftforge": "forge", "org.quiltmc.quilt-loader": "quilt"}


def _bases() -> list[Path]:
    if sys.platform == "win32":
        root = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    else:
        root = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    bases = [root / d / "instances" for d in LAUNCHER_DIRS]
    if sys.platform.startswith("linux"):
        bases.append(Path.home() / ".var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher/instances")
    return bases


def find_instances() -> list[Path]:
    out = []
    for base in _bases():
        try:
            out.extend(sorted(p for p in base.iterdir() if (p / "instance.cfg").is_file()))
        except OSError:
            continue
    return list(dict.fromkeys(out))


def source_name(inst: Path) -> str:
    launcher = {"ElyPrismLauncher": "PineconeMC", "PrismLauncher": "Prism Launcher"}.get(inst.parent.parent.name)
    return f"{launcher} · {inst.name}" if launcher else inst.name


def game_folder(inst: Path) -> Path:
    for folder in ("minecraft", ".minecraft"):
        src = inst / folder
        if src.is_dir():
            if _linked(src):
                raise ValueError(t("Папка игры является ссылкой. Выбери сборку с обычной папкой игры."))
            return src
    raise ValueError(t("В сборке нет папки minecraft или .minecraft. Запусти её один раз в исходном лаунчере."))


def read_versions(inst: Path) -> tuple[str, str, str]:
    try:
        data = json.loads((Path(inst) / "mmc-pack.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ValueError(t("Выбери папку сборки с файлом mmc-pack.json. Проверь, что файл читается.")) from exc

    components = data.get("components") if isinstance(data, dict) else None
    invalid = t("Проверь версии Minecraft и загрузчика в mmc-pack.json.")
    if not isinstance(components, list):
        raise ValueError(invalid)
    mc, loader, lv = "", "vanilla", ""
    for c in components:
        if not isinstance(c, dict) or not isinstance(c.get("uid"), str):
            raise ValueError(invalid)
        uid = c["uid"]
        if uid != "net.minecraft" and uid not in LOADER_UIDS:
            continue
        version = c.get("version")
        if not isinstance(version, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._+ -]*", version):
            raise ValueError(invalid)
        if uid == "net.minecraft" and not mc:
            mc = version
        elif uid in LOADER_UIDS and loader == "vanilla":
            loader, lv = LOADER_UIDS[uid], version
        else:
            raise ValueError(invalid)
    if not mc:
        raise ValueError(invalid)
    return mc, loader, lv


def _linked(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _check_link(path: Path) -> None:
    if _linked(path):
        raise ValueError(t("В сборке есть ссылка «{name}». Замени её копией файла или папки.", name=path.name))


def _check_folder(directory, names):
    for name in names:
        _check_link(Path(directory) / name)
    return []


def import_instance(inst: Path, game_dir: Path, progress=None, *, include_worlds=True) -> None:
    src = game_folder(Path(inst))
    game_dir = Path(game_dir)
    if game_dir.resolve().is_relative_to(src.resolve()):
        raise ValueError(t("Выбери исходную сборку за пределами папки установки."))
    skip = SKIP if include_worlds else SKIP | {"saves"}
    items = [p for p in src.iterdir() if p.name.casefold() not in skip]
    game_dir.mkdir(parents=True, exist_ok=True)
    for n, p in enumerate(items, 1):
        _check_link(p)
        target = game_dir / p.name
        if p.is_dir():
            shutil.copytree(p, target, ignore=_check_folder)
        else:
            shutil.copy2(p, target)
        if progress:
            progress(p.name, n, len(items))


def install_copy(lay: Layout, inst: Path, name: str, include_worlds: bool, installer, progress, *, reserved=()):
    """Only make the new pack visible once the copy and runtime setup have succeeded."""
    mc, loader, lv = read_versions(inst)
    with tempfile.TemporaryDirectory(dir=lay.instances, prefix=".import-") as scratch:
        stage = Path(scratch) / "pack"
        import_instance(inst, stage, lambda item, cur, mx: progress(t("Копирую {item}", item=item), cur, mx),
                        include_worlds=include_worlds)
        installer.ensure(mc, loader, lv, lambda s, c, m: progress(f"Minecraft: {s}", c, m))
        taken = {p.name.casefold() for p in lay.instances.iterdir()} | set(reserved) | {"net"}
        pid = new_pack_id(name, taken)
        lp = localpacks.LocalPack(pid, name, "0.0", mc, loader, lv)
        localpacks.write_metadata(stage, lp)
        stage.rename(localpacks.game_dir(lay, pid))
    return lp
