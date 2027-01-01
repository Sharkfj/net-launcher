"""Blend neighbouring tab highlights with a curved neck as their edges approach."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainterPath

from netlauncher.ui.theme import qcolor


def joined_shape(first: QRectF, second: QRectF) -> QPainterPath:
    a, b = sorted((first, second), key=lambda r: r.center().x())
    path = QPainterPath()
    path.setFillRule(Qt.FillRule.WindingFill)
    for r in (a, b):
        path.addRoundedRect(r, r.height() / 2, r.height() / 2)
    gap = b.left() - a.right()
    radius = min(a.height(), b.height()) / 2
    if radius <= 0 or gap >= 1.6 * radius or gap < -radius:
        return path
    # Two opposing Bezier curves join the inner semicircles. The neck thins
    # to a point as the highlights separate, then breaks into two drops.
    strength = max(0., min(1., 1 - gap / (1.6 * radius)))
    x1, x2 = a.right() - a.height() / 2, b.left() + b.height() / 2
    mid, y = (x1 + x2) / 2, a.center().y()
    neck = radius * strength ** 1.6
    half = (x2 - x1) / 4
    bridge = QPainterPath()
    bridge.moveTo(x1, a.top())
    bridge.cubicTo(x1 + half, a.top(), mid - half, y - neck, mid, y - neck)
    bridge.cubicTo(mid + half, y - neck, x2 - half, b.top(), x2, b.top())
    bridge.lineTo(x2, b.bottom())
    bridge.cubicTo(x2 - half, b.bottom(), mid + half, y + neck, mid, y + neck)
    bridge.cubicTo(mid - half, y + neck, x1 + half, a.bottom(), x1, a.bottom())
    bridge.closeSubpath()
    return path.united(bridge)


def paint_tabs(p, active, hover, amount, pointer):
    base = QRectF(active).adjusted(0, 3, 0, -3)
    path = QPainterPath()
    path.addRoundedRect(base, base.height() / 2, base.height() / 2)
    tint = qcolor("accent")
    tint.setAlpha(70)
    if hover is not None and hover != active and amount > .01:
        drop = QRectF(hover).adjusted(0, 3, 0, -3)
        center = drop.center()
        width = 8 + (drop.width() - 8) * amount
        x = center.x() + max(-drop.width() / 2, min(drop.width() / 2, pointer - center.x())) * (1 - amount)
        height = drop.height() * amount
        drop = QRectF(x - width / 2, center.y() - height / 2, width, height)
        path = joined_shape(base, drop)
        gradient = QLinearGradient(base.center(), drop.center())
        gradient.setColorAt(0, tint)
        gradient.setColorAt(.55, QColor(89, 205, 255, int(98 * amount)))
        gradient.setColorAt(1, QColor(122, 136, 255, int(59 * amount)))
        p.fillPath(path, gradient)
    else:
        p.fillPath(path, tint)
