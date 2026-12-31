"""Review a Prism or PineconeMC instance before copying it into the library."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QFileDialog, QLineEdit, QSizePolicy

from netlauncher import importer
from netlauncher.i18n import t
from netlauncher.ui.pages.common import hbox, label, vbox
from netlauncher.ui.widgets import AccentButton, CompactCombo, GhostButton, Toggle


class ImportDialog(QDialog):
    def __init__(self, instances: list[Path], selected: Path | None = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("Перенос сборки"))
        self.setObjectName("importPack")
        self.setStyleSheet("QDialog#importPack { background: #121C30; }")
        self.setFixedWidth(520)
        layout = vbox(self, (24, 22, 24, 22), 12)
        layout.addWidget(label(t("Перенос сборки"), 19, 650, display=True))
        layout.addWidget(label(t("Выбери сборку Prism Launcher или PineconeMC. Исходная папка останется без изменений."),
                               10.5, role="muted", wrap=True))
        row = hbox()
        self.source = CompactCombo()
        self.source.setAccessibleName(t("Исходная сборка"))
        self.source.setPlaceholderText(t("Сборки не найдены"))
        self.source.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        row.addWidget(self.source, 1)
        self.browse = GhostButton(t("Выбрать папку"))
        self.browse.setAutoDefault(False)
        self.browse.clicked.connect(self._browse)
        row.addWidget(self.browse)
        layout.addLayout(row)
        self.detail = label("", 10, role="muted", wrap=True)
        self.detail.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.detail)
        layout.addWidget(label(t("Название сборки"), 10.5, 600))
        self.name = QLineEdit()
        self.name.setAccessibleName(t("Название сборки"))
        self.name.setMaxLength(80)
        layout.addWidget(self.name)
        row = hbox()
        self.worlds = Toggle()
        self.worlds.setAccessibleName(t("Копировать миры"))
        self.worlds.setChecked(True)
        row.addWidget(self.worlds)
        row.addWidget(label(t("Копировать миры"), 10.5), 1)
        layout.addLayout(row)
        layout.addWidget(label(t("Перед переносом закрой игру. Моды, настройки и скриншоты будут скопированы."),
                               10, role="muted", wrap=True))
        actions = hbox()
        actions.addStretch(1)
        cancel = GhostButton(t("Отмена"))
        cancel.setAutoDefault(False)
        cancel.clicked.connect(self.reject)
        actions.addWidget(cancel)
        self.submit = AccentButton(t("Перенести"))
        self.submit.setDefault(True)
        self.submit.clicked.connect(self.accept)
        actions.addWidget(self.submit)
        layout.addSpacing(4)
        layout.addLayout(actions)

        for path in instances:
            self._add(path)
        if selected is not None:
            self._select(selected)
        elif instances:
            self.source.setCurrentIndex(0)
        self.source.currentIndexChanged.connect(self._review)
        self.name.textChanged.connect(self._validate)
        self._review()

    def _add(self, path: Path):
        self.source.addItem(importer.source_name(path), path)
        self.source.setItemData(self.source.count() - 1, str(path), Qt.ItemDataRole.ToolTipRole)

    def _select(self, path: Path):
        for i in range(self.source.count()):
            if path == self.source.itemData(i):
                self.source.setCurrentIndex(i)
                return
        self._add(path)
        self.source.setCurrentIndex(self.source.count() - 1)

    def _browse(self):
        folder = QFileDialog.getExistingDirectory(self, t("Выбери папку сборки с файлом mmc-pack.json"))
        if folder:
            path = Path(folder)
            if path.name in ("minecraft", ".minecraft") and (path.parent / "mmc-pack.json").is_file():
                path = path.parent
            self._select(path)
            self._review()

    def _review(self):
        path = self.source.currentData()
        self.source.setToolTip(str(path) if path else "")
        self.name.setEnabled(False)
        self.name.clear()
        self.worlds.setEnabled(False)
        self._validate()
        if path is None:
            self.detail.setText(t("Укажи папку сборки с файлом mmc-pack.json."))
            return
        try:
            mc, loader, lv = importer.read_versions(path)
            game = importer.game_folder(path)
        except (OSError, ValueError) as exc:
            self.detail.setText(str(exc))
            return
        engine = {"fabric": "Fabric", "forge": "Forge", "neoforge": "NeoForge",
                  "quilt": "Quilt", "vanilla": "Vanilla"}[loader]
        self.detail.setText(f"Minecraft {mc}   ·   {engine} {lv}".rstrip())
        self.worlds.setEnabled((game / "saves").is_dir())
        self.name.setEnabled(True)
        self.name.setText(path.name)

    def _validate(self):
        self.submit.setEnabled(self.name.isEnabled() and bool(self.name.text().strip()))
