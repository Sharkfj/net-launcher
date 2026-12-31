import json
from types import SimpleNamespace

import pytest

from netlauncher import i18n, importer, localpacks
from netlauncher.ui.pages.import_pack import ImportDialog


@pytest.fixture
def prism(tmp_path):
    inst = tmp_path / "PrismLauncher" / "instances" / "Остров"
    root = inst / ".minecraft"
    for folder in ("mods", "saves/Island", "logs", ".net", "screenshots"):
        (root / folder).mkdir(parents=True)
    (root / "mods/one.jar").write_bytes(b"mod")
    (root / "saves/Island/level.dat").write_bytes(b"world")
    (root / "options.txt").write_bytes(b"options")
    (root / ".net/state.json").write_bytes(b"foreign")
    (inst / "instance.cfg").touch()
    (inst / "mmc-pack.json").write_text(json.dumps({"components": [
        {"uid": "net.minecraft", "version": "1.21.1"},
        {"uid": "net.fabricmc.fabric-loader", "version": "0.16.9"}]}), encoding="utf-8-sig")
    return inst


@pytest.mark.parametrize("worlds", [True, False])
def test_separate_copy(home, prism, worlds):
    (home.instances / "mine").mkdir()
    (home.instances / "mine/keep").touch()
    calls = []
    installer = SimpleNamespace(ensure=lambda *args: calls.append(args[:3]))
    pack = importer.install_copy(home, prism, "Mine", worlds, installer, lambda *a: None, reserved={"mine-2"})
    assert calls == [("1.21.1", "fabric", "0.16.9")]
    assert pack.id == "mine-3" and localpacks.get(home, pack.id) == pack
    dest = home.instances / pack.id
    assert (dest / "mods/one.jar").read_bytes() == b"mod"
    assert (dest / "options.txt").read_bytes() == b"options"
    assert (dest / "saves/Island/level.dat").exists() == worlds
    assert not (dest / ".net/state.json").exists() and not (dest / "logs").exists()
    assert (home.instances / "mine/keep").exists()
    assert (prism / ".minecraft/saves/Island/level.dat").read_bytes() == b"world"


@pytest.mark.parametrize("step", ["copy", "runtime"])
def test_failed_import_is_not_published(home, prism, monkeypatch, step):
    def fail(*args, **kwargs):
        assert localpacks.list_installed(home) == []
        raise OSError("failed")

    if step == "copy":
        monkeypatch.setattr(importer.shutil, "copy2", fail)
    with pytest.raises(OSError, match="failed"):
        importer.install_copy(home, prism, ".NET", True, SimpleNamespace(ensure=fail), lambda *a: None)
    assert list(home.instances.iterdir()) == []
    assert (prism / ".minecraft/mods/one.jar").exists()


@pytest.mark.parametrize("data", ["{", "[]", "{}", '{"components":[null]}',
                                  '{"components":[{"uid":"net.minecraft","version":"../invalid"}]}',
                                  '{"components":[{"uid":"net.minecraft","version":"1.20"},{"uid":"net.minecraftforge"}]}'])
def test_bad_manifest(prism, data):
    (prism / "mmc-pack.json").write_text(data)
    with pytest.raises(ValueError, match="mmc-pack.json"):
        importer.read_versions(prism)


def test_nested_link_aborts_import(home, prism, monkeypatch):
    linked = importer._linked
    monkeypatch.setattr(importer, "_linked", lambda p: p.name == "one.jar" or linked(p))
    with pytest.raises(ValueError, match="one.jar"):
        importer.install_copy(home, prism, "Island", True, None, lambda *a: None)
    assert list(home.instances.iterdir()) == []


def test_manual_folder_preview_and_invalid_input(prism, monkeypatch):
    i18n.set_language("en")
    dialog = ImportDialog([])
    assert not dialog.submit.isEnabled()
    assert dialog.source.placeholderText() == "No packs found"
    folders = iter([str(prism.parent), str(prism / ".minecraft")])
    monkeypatch.setattr("netlauncher.ui.pages.import_pack.QFileDialog.getExistingDirectory",
                        lambda *a: next(folders))
    dialog.browse.click()
    assert "mmc-pack.json" in dialog.detail.text() and not dialog.submit.isEnabled()
    dialog.browse.click()
    assert dialog.source.currentData() == prism
    assert "Prism Launcher" in dialog.source.currentText()
    assert "Fabric 0.16.9" in dialog.detail.text() and dialog.name.text() == prism.name
    assert dialog.submit.isEnabled() and dialog.worlds.isChecked()
    dialog.name.setText("  ")
    assert not dialog.submit.isEnabled()
    dialog.close()
