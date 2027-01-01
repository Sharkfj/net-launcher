"""User settings stored as JSON."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path


@dataclass
class Settings:
    max_ram_mb: int = 0  # 0 = auto (recommended_ram_mb)
    fullscreen: bool = True
    width: int = 1600
    height: int = 900
    animations: bool = True
    modern_ui: bool = True
    liquid_effect: bool = True
    compact_library: bool = False
    favorites: list[str] = field(default_factory=list)
    recent_packs: list[str] = field(default_factory=list)
    play_seconds: dict[str, int] = field(default_factory=dict)
    pack_ram: dict[str, int] = field(default_factory=dict)
    discord_presence: bool = True
    discord_app_id: str = ""
    author_mode: bool = False
    github_repo: str = ""
    github_token: str = ""
    last_world: str = ""
    source_instance: str = ""
    selected_pack: str = "net"
    curseforge_key: str = ""
    first_run_done: bool = False
    friends_url: str = ""
    language: str = "en"
    backgrounds: bool = True
    supporter_accounts: dict = field(default_factory=dict)
    profile_cosmetics: dict = field(default_factory=dict)
    author_cosmetic_receipt: str = ""
    shortcut_asked: bool = False


def load_settings(path: Path) -> Settings:
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Settings()
    if not isinstance(raw, dict):
        return Settings()
    known = {f.name: f.type for f in fields(Settings)}
    defaults = Settings()
    kwargs = {}
    for name in known:
        if name in raw and isinstance(raw[name], type(getattr(defaults, name))):
            kwargs[name] = raw[name]
    for name in ("favorites", "recent_packs"):
        if name in kwargs:
            kwargs[name] = list(dict.fromkeys(x for x in kwargs[name] if isinstance(x, str) and x))
    for name in ("play_seconds", "pack_ram"):
        if name in kwargs:
            kwargs[name] = {k: v for k, v in kwargs[name].items() if type(v) is int and v >= 0}
    return Settings(**kwargs)


def save_settings(path: Path, s: Settings) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # holds GitHub / CurseForge tokens
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps(asdict(s), ensure_ascii=False, indent=2))
    if os.name != "nt":
        os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def recommended_ram_mb(total_mb: int) -> int:
    value = min(max(total_mb // 2, 3072), 8192)
    return value - value % 512
