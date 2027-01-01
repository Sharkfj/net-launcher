"""Packs tab: every installed pack with play, open, folder and delete."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QPainter
from PySide6.QtWidgets import QGridLayout, QLabel, QLineEdit, QMenu, QScrollArea, QSizePolicy, QWidget

from netlauncher import localpacks
from netlauncher.i18n import t
from netlauncher.ui import jobs
from netlauncher.ui.pages import common
from netlauncher.ui.pages.home import _error_text
from netlauncher.ui.pages.common import hbox, label, vbox
from netlauncher.ui.covers import Favorite, draw_cover
from netlauncher.ui.widgets import AccentButton, CompactCombo, GhostButton, GlassCard

LOADER_NAMES = {"fabric": "Fabric", "forge": "Forge", "neoforge": "NeoForge", "quilt": "Quilt", "vanilla": "Minecraft"}


class PackRow(GlassCard):
    def __init__(self, lp: localpacks.LocalPack, official: bool, parent=None, *, ctx=None, tile=False):
        super().__init__(parent, hoverable=True)
        self.pack_id = lp.id
        self.pack, self.ctx, self.tile = lp, ctx, tile
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.favorite = Favorite(lp, ctx) if ctx and ctx.settings.modern_ui else None
        row = hbox(None if tile else self, (0, 0, 0, 0) if tile else (18, 14, 14, 14), 8)
        if self.favorite and not tile:
            row.addWidget(self.favorite)
        col = vbox(None, (0, 0, 0, 0), 2)
        head = hbox(None, (0, 0, 0, 0), 8)
        self.title = label(lp.name, 12, 620)
        self.title.setTextFormat(Qt.TextFormat.PlainText)
        self.title.setToolTip(lp.name)
        self.title.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        head.addWidget(self.title, 1)
        self.tag = QLabel(t('официальная'))
        self.tag.setStyleSheet("color: #a9cbff; background: rgba(76,154,255,0.12); padding: 2px 8px; border-radius: 6px;")
        self.tag.setVisible(official)
        if not tile:
            head.addWidget(self.tag)
        col.addLayout(head)
        loader = LOADER_NAMES.get(lp.loader, lp.loader)
        self.meta = label(f"{loader} {lp.mc_version}" if lp.loader != "vanilla" else f"Minecraft {lp.mc_version}", 10,
                          role="muted")
        col.addWidget(self.meta)
        if not tile:
            row.addLayout(col, 1)
        self.play_btn = AccentButton(t('Играть'))
        self.mods_btn = GhostButton(t("Добавить моды"))
        self.open_btn = GhostButton(t("Открыть сборку"))
        self.more_btn = GhostButton(t("Ещё"))
        menu = QMenu(self.more_btn)
        self.folder_action = menu.addAction(t("Открыть папку"))
        self.copy_action = menu.addAction(t("Тестовая копия"))
        menu.addSeparator()
        self.delete_action = menu.addAction(t("Удалить"))
        self.more_btn.setMenu(menu)
        if tile:
            self.setFixedHeight(208)
            layout = vbox(self, (15, 12, 15, 15), 8)
            toolbar = hbox(spacing=6)
            toolbar.addWidget(self.favorite)
            toolbar.addWidget(self.tag)
            toolbar.addStretch()
            self.more_btn.setToolTip(t("Ещё"))
            self.more_btn.setText("•••")
            self.more_btn.setAccessibleName(t("Ещё"))
            toolbar.addWidget(self.more_btn)
            layout.addLayout(toolbar)
            layout.addStretch()
            layout.addLayout(col)
            self.open_btn.setToolTip(t("Открыть сборку"))
            self.open_btn.setAccessibleName(t("Открыть сборку"))
            self.open_btn.setText("↗")
            self.open_btn.setFixedWidth(40)
            row.addWidget(self.play_btn, 1)
            row.addWidget(self.mods_btn)
            row.addWidget(self.open_btn)
            layout.addLayout(row)
            self.title.setCursor(Qt.CursorShape.PointingHandCursor)
            self.title.mousePressEvent = lambda event: self.open_btn.click() if event.button() == Qt.MouseButton.LeftButton else None
        else:
            for button in (self.play_btn, self.mods_btn, self.open_btn, self.more_btn):
                row.addWidget(button)

    def paintEvent(self, event):
        if not self.tile:
            return super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        draw_cover(p, r, self.pack, self.ctx.settings.selected_pack == self.pack_id,
                   self.underMouse(), self.ctx.settings.backgrounds)


class PacksPage(QWidget):
    def __init__(self, ctx, window=None, parent=None):
        super().__init__(parent)
        self.ctx, self.window = ctx, window
        outer = vbox(self, (16, 8, 16, 16), 10)
        top = hbox(None, (0, 0, 0, 0), 10)
        top.addWidget(label(t('Сборки'), 22, 600, display=True))
        top.addStretch(1)
        self.import_btn = GhostButton(t("Перенести сборку"))
        self.import_btn.clicked.connect(self._import_pack)
        top.addWidget(self.import_btn)
        self.new_btn = GhostButton(t('Новая сборка'))
        self.new_btn.clicked.connect(self._new_pack)
        top.addWidget(self.new_btn)
        outer.addLayout(top)
        self.filters = QWidget()
        filters = hbox(self.filters)
        self.search = QLineEdit()
        self.search.setClearButtonEnabled(True)
        self.search.setPlaceholderText(t("Поиск по названию, версии или загрузчику"))
        self.search.setAccessibleName(t("Поиск сборок"))
        self.loader = CompactCombo()
        self.loader.addItem(t("Все загрузчики"), "")
        for key, name in LOADER_NAMES.items():
            self.loader.addItem("Vanilla" if key == "vanilla" else name, key)
        self.loader.setAccessibleName(t("Все загрузчики"))
        self.only_favorites = GhostButton(t("Избранное"))
        self.only_favorites.setCheckable(True)
        self.view_btn = GhostButton()
        self.view_btn.clicked.connect(self._view)
        filters.addWidget(self.search, 1)
        for widget in (self.loader, self.only_favorites, self.view_btn):
            filters.addWidget(widget)
        outer.addWidget(self.filters)
        self.no_results = label(t("Сборки не найдены. Измени запрос или фильтр."), 11, role="muted")
        outer.addWidget(self.no_results)
        self.empty = label(t('Сборок пока нет. Поставь сборку во вкладке «Официальные» или создай свою.'), 10.5,
                           role="muted", wrap=True)
        outer.addWidget(self.empty)
        inner = QWidget()
        self.list = QGridLayout(inner)
        self.list.setContentsMargins(0, 4, 4, 0)
        self.list.setSpacing(14)
        self.list.setAlignment(Qt.AlignmentFlag.AlignTop)
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setWidget(inner)
        sa.setFrameShape(QScrollArea.Shape.NoFrame)
        outer.addWidget(sa, 1)
        self.rows: list[PackRow] = []
        self.copying = False
        self.columns = 1
        self.search.textChanged.connect(self._filter)
        self.loader.currentIndexChanged.connect(self._filter)
        self.only_favorites.toggled.connect(self._filter)
        self.apply_design()

    def apply_design(self):
        self.filters.setVisible(self.ctx.settings.modern_ui)
        self.refresh()

    def _view(self):
        s = self.ctx.settings
        s.compact_library = not s.compact_library
        self.ctx.save()
        self.refresh()

    def _column_count(self):
        if not self.ctx.settings.modern_ui or self.ctx.settings.compact_library:
            return 1
        return 3 if self.width() >= 1080 else 2

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.columns != self._column_count():
            self._filter()

    def _filter(self):
        self.columns = self._column_count()
        query = self.search.text().strip().casefold()
        loader = self.loader.currentData()
        favorites = self.only_favorites.isChecked()
        self.only_favorites.setText(t("Все сборки") if favorites else t("Избранное"))
        count = 0
        for col in range(3):
            self.list.setColumnStretch(col, 1 if col < self.columns else 0)
        for row in self.rows:
            lp = row.pack
            text = f"{lp.name} {lp.mc_version} {lp.loader} {lp.loader_version}".casefold()
            visible = (not self.ctx.settings.modern_ui or
                       (query in text and (not loader or loader == lp.loader)
                        and (not favorites or lp.id in self.ctx.settings.favorites)))
            self.list.removeWidget(row)
            row.setVisible(visible)
            if visible:
                self.list.addWidget(row, count // self.columns, count % self.columns)
                count += 1
        self.no_results.setVisible(bool(self.rows) and not count)

    def _favorite_changed(self):
        self._filter()
        if self.window:
            home = self.window.page("home")
            if hasattr(home, "refresh_recent"):
                home.refresh_recent()

    def on_shown(self) -> None:
        self.refresh()

    def refresh(self) -> None:
        for r in self.rows:
            r.setParent(None)
            r.deleteLater()
        self.rows = []
        tile = self.ctx.settings.modern_ui and not self.ctx.settings.compact_library
        self.view_btn.setText(t("Списком") if tile else t("Плиткой"))
        cat = getattr(self.ctx, "catalog", None)
        packs = localpacks.list_installed(self.ctx.lay)
        self.empty.setVisible(not packs)
        self.import_btn.setEnabled(not self.copying)

        def is_official(lp):
            return lp.official or (cat is not None and cat.get(lp.id) is not None)
        packs.sort(key=lambda lp: (not is_official(lp), lp.name.lower()))
        for lp in packs:
            official = is_official(lp)
            r = PackRow(lp, official, self.list.parentWidget(), ctx=self.ctx, tile=tile)
            if r.favorite:
                r.favorite.clicked.connect(self._favorite_changed)
            r.play_btn.clicked.connect(lambda _=False, pid=lp.id: self._play(pid))
            r.mods_btn.setVisible(localpacks.can_add_mods(lp, self.ctx.settings, cat))
            if self.window is not None and hasattr(self.window, "open_mod_browser"):
                r.mods_btn.clicked.connect(lambda _=False, pid=lp.id: self.window.open_mod_browser(pid))
            r.open_btn.clicked.connect(lambda _=False, pid=lp.id: self._open(pid))
            r.folder_action.triggered.connect(lambda _=False, pid=lp.id: QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(localpacks.game_dir(self.ctx.lay, pid)))))
            r.copy_action.setEnabled(not self.copying)
            r.copy_action.triggered.connect(lambda _=False, lp=lp: self._copy(lp))
            r.delete_action.triggered.connect(lambda _=False, lp=lp: self._delete(lp))
            self.rows.append(r)
        self._filter()

    def _select(self, pack_id: str) -> None:
        home = self.window.page("home") if self.window is not None else None
        if home is not None and hasattr(home, "pick_pack"):
            home.pick_pack(pack_id)
        else:
            self.ctx.settings.selected_pack = pack_id
            self.ctx.save()

    def _play(self, pack_id: str) -> None:
        self._select(pack_id)
        if self.window is not None:
            self.window.open_page("home")
            home = self.window.page("home")
            if hasattr(home, "play"):
                home.play()

    def _open(self, pack_id: str) -> None:
        self._select(pack_id)
        if self.window is not None and hasattr(self.window, "open_pack"):
            self.window.open_pack(pack_id)

    def _import_pack(self) -> None:
        if self.window is not None and not self.copying:
            self.window.page("home").import_instance()

    def _new_pack(self) -> None:
        if self.window is None:
            return
        self.window.open_page("home")
        home = self.window.page("home")
        if hasattr(home, "open_creator"):
            home.open_creator()

    def _copy(self, lp: localpacks.LocalPack) -> None:
        if self.copying or self.window is None:
            return
        home = self.window.page("home")
        if getattr(home, "proc", None) is not None:
            self.window.toast(t("Закрой Minecraft перед копированием сборки."), "error")
            return
        ok, worlds = common.confirm_with_option(
            self, t("Тестовая копия"),
            t("Создать отдельную сборку с модами и настройками из «{name}»?", name=lp.name),
            t("Создать копию"), t("Копировать миры"), False)
        if not ok:
            return
        self.copying = True
        self.refresh()
        reserved = {entry.id for entry in self.ctx.catalog.packs} if self.ctx.catalog else set()
        name = t("{name} · тест", name=lp.name)

        def finished(pack=None, error=None):
            self.copying = False
            self.refresh()
            if error is not None:
                self.window.toast(_error_text(error), "error")
                return
            self.window.toast(t("Тестовая копия готова."))
            self._open(pack.id)

        jobs.run(lambda _: localpacks.test_copy(self.ctx.lay, lp, name, worlds, reserved=reserved),
                 on_done=finished, on_error=lambda error: finished(error=error))

    def _delete(self, lp: localpacks.LocalPack) -> None:
        ok, keep = common.confirm_with_option(
            self, t('Удаление сборки'), t('Удалить сборку «{name}»? Моды, настройки и снимки удалятся.', name=lp.name),
            t('Удалить'), t('Сохранить миры'), True)
        if not ok:
            return
        kept = localpacks.delete(self.ctx.lay, lp.id, keep_worlds=keep)
        self.ctx.settings.play_seconds.pop(lp.id, None)
        self.ctx.settings.pack_ram.pop(lp.id, None)
        for ids in (self.ctx.settings.recent_packs, self.ctx.settings.favorites):
            if lp.id in ids:
                ids.remove(lp.id)
        self.ctx.save()
        if self.ctx.settings.selected_pack == lp.id:
            rest = localpacks.list_installed(self.ctx.lay)
            self.ctx.settings.selected_pack = rest[0].id if rest else ""
            self.ctx.save()
        if self.window is not None:
            home = self.window.page("home")
            if hasattr(home, "refresh"):
                home.refresh()
            if hasattr(self.window, "toast"):
                self.window.toast(t('Сборка удалена. Миры лежат в папке backups.') if kept else t('Сборка удалена.'))
        self.refresh()
