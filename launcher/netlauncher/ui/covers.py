"""Local, deterministic pack art. No network or player images are needed."""

import math
import random
from functools import lru_cache

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QAbstractButton, QSizePolicy

from netlauncher.i18n import t
from netlauncher.ui.theme import font, qcolor


PALETTES = [
    ("#071632", "#375b9a", "#f7ab83", "#553d6b", "#24264b", "#101934"),
    ("#081129", "#194462", "#73d9c2", "#2d6881", "#193851", "#0b1930"),
    ("#120f30", "#4b408a", "#ec9ddd", "#614581", "#33295e", "#161733"),
    ("#0d1531", "#264475", "#71b7ec", "#345482", "#1a3156", "#0c1a32"),
]


def palette(pack):
    return {"fabric": 1, "neoforge": 0, "forge": 2, "quilt": 2}.get(pack.loader, 3)


@lru_cache(maxsize=48)
def landscape(key, style):
    rng = random.Random(key)
    img = QImage(320, 160, QImage.Format.Format_RGB32)
    p = QPainter(img)
    dark, sky, horizon, far, mid, front = PALETTES[style]
    g = QLinearGradient(0, 0, 0, 108)
    for k, color in [(0, dark), (.56, sky), (1, horizon)]:
        g.setColorAt(k, QColor(color))
    p.fillRect(img.rect(), g)
    for _ in range(110):
        p.fillRect(rng.randrange(320), rng.randrange(68), 1, 1, QColor(211, 235, 255, rng.randrange(60, 170)))
    moon = rng.randrange(196, 252)
    for y in range(-14, 15):
        dx = round(math.sqrt(14**2 - y*y))
        p.fillRect(moon-dx, 61+y, 2*dx+1, 1, QColor("#fff2d6" if style == 0 else "#d7f0ff"))
    for _ in range(26):
        p.fillRect(rng.randrange(320), rng.randrange(53, 89), rng.randrange(6, 40), rng.randrange(1, 4),
                   QColor(238, 222, 243, rng.randrange(16, 54)))
    for layer, color in enumerate((far, mid, front)):
        phase = rng.random()*6
        height = rng.randrange(7, 16)
        for x in range(320):
            y = int(89 + layer*17 + height*math.sin(x/32 + phase) +
                    4*math.sin(x/7+phase) + 2*math.cos(x/3) + rng.randrange(3))
            p.fillRect(x, y, 1, 160-y, QColor(color))
            if layer and rng.random() < .18:
                h = rng.randrange(5, 12) * layer
                for j in range(h):
                    w = int((j + (j % 5))*.22)
                    p.fillRect(x-w, y-h+j+1, 2*w+1, 1, QColor(color))
    p.end()
    return img


def draw_cover(p, rect, pack, selected, hover, art=True):
    path = QPainterPath()
    path.addRoundedRect(rect, 15, 15)
    p.save()
    p.setClipPath(path)
    if art:
        image = landscape(pack.id, palette(pack))
        p.drawImage(rect, image, QRectF(0, 12, 320, 142))
    else:
        p.fillRect(rect, qcolor("card"))
    g = QLinearGradient(0, rect.top(), 0, rect.bottom())
    g.setColorAt(0, QColor(6, 11, 24, 42))
    g.setColorAt(.38, QColor(6, 11, 24, 65))
    g.setColorAt(.74, QColor(7, 15, 31, 218))
    g.setColorAt(1, QColor(7, 15, 31, 249))
    p.fillRect(rect, g)
    p.restore()
    p.setPen(QPen(qcolor("accent" if selected else "muted" if hover else "border"), 1.8 if selected else 1))
    p.drawPath(path)


class Favorite(QAbstractButton):
    def __init__(self, pack, ctx, parent=None):
        super().__init__(parent)
        self.ctx, self.pack_id = ctx, pack.id
        self.setFixedSize(32, 32)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self.setChecked(pack.id in ctx.settings.favorites)
        self.setAccessibleName(t("Избранное") + " · " + pack.name)
        self.setToolTip(t("Избранное"))
        self.clicked.connect(self._save)

    def _save(self, checked):
        favs = self.ctx.settings.favorites
        if checked and self.pack_id not in favs:
            favs.append(self.pack_id)
        elif not checked and self.pack_id in favs:
            favs.remove(self.pack_id)
        self.ctx.save()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(7, 16, 31, 230 if self.underMouse() else 180))
        p.drawRoundedRect(self.rect(), 10, 10)
        star = QPainterPath()
        for i in range(10):
            a = math.pi * i / 5
            r = 9 if i % 2 == 0 else 4.4
            (star.lineTo if i else star.moveTo)(16+r*math.sin(a), 16-r*math.cos(a))
        star.closeSubpath()
        p.setPen(QPen(QColor("#ffdc88") if self.isChecked() else qcolor("text"), 1.5))
        p.setBrush(QColor("#ffdc88") if self.isChecked() else Qt.BrushStyle.NoBrush)
        p.drawPath(star)


class RecentCard(QAbstractButton):
    def __init__(self, pack, ctx, selected):
        super().__init__()
        self.pack, self.ctx, self.selected = pack, ctx, selected
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(106)
        self.setMaximumHeight(155)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(pack.name)
        self.setToolTip(pack.name)
        self.favorite = Favorite(pack, ctx, self)
        self.loader = {"neoforge": "NeoForge", "vanilla": "Minecraft"}.get(pack.loader, pack.loader.title())

    def resizeEvent(self, e):
        self.favorite.move(self.width() - 44, 11)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        draw_cover(p, r, self.pack, self.selected or self.hasFocus(), self.underMouse(), self.ctx.settings.backgrounds)
        p.setFont(font(8.5, 550))
        tag = t("Выбрана") if self.selected else self.loader
        pill = QRectF(14, 13, p.fontMetrics().horizontalAdvance(tag)+18, 24)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(7, 16, 31, 190))
        p.drawRoundedRect(pill, 8, 8)
        p.setPen(qcolor("text"))
        p.drawText(pill, Qt.AlignmentFlag.AlignCenter, tag)
        p.setFont(font(13, 660))
        p.drawText(16, self.height()-35, p.fontMetrics().elidedText(self.pack.name, Qt.TextElideMode.ElideRight,
                                                                   self.width()-32))
        p.setFont(font(9.5, 490))
        p.setPen(QColor("#bdcfe7"))
        seconds = self.ctx.settings.play_seconds.get(self.pack.id, 0)
        duration = t(" · {n} мин", n=seconds // 60) if seconds >= 60 else ""
        p.drawText(16, self.height()-15, f"{self.loader}  ·  {self.pack.mc_version}{duration}")
