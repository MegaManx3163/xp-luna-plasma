#!/usr/bin/env python3
"""Render a QML file offscreen to PNG:  qml_shot.py file.qml out.png [W H] [--prop name=value ...]"""
import sys
from PyQt6.QtCore import QUrl, QTimer
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtQuick import QQuickView

app = QGuiApplication(sys.argv[:1] + ["-platform", "offscreen"])
src, out = sys.argv[1], sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 and sys.argv[3].isdigit() else (1920, 1080)
v = QQuickView()
v.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
v.resize(W, H)
if "--sddm" in sys.argv:
    from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, Qt, QAbstractListModel, QModelIndex

    class Users(QAbstractListModel):
        rows = [("user", "User", ""), ("guest", "Guest", "")]
        roles = {Qt.ItemDataRole.UserRole + 1: b"name", Qt.ItemDataRole.UserRole + 2: b"realName",
                 Qt.ItemDataRole.UserRole + 3: b"icon"}
        def rowCount(self, parent=QModelIndex()): return len(self.rows)
        def roleNames(self): return self.roles
        def data(self, i, role): return self.rows[i.row()][role - Qt.ItemDataRole.UserRole - 1]
        @pyqtProperty(int, constant=True)
        def lastIndex(self): return 0

    class Sessions(QObject):
        @pyqtProperty(int, constant=True)
        def lastIndex(self): return 0

    class Sddm(QObject):
        loginFailed = pyqtSignal()
        @pyqtSlot(str, str, int)
        def login(self, u, p, s): print("login", u)
        @pyqtSlot()
        def powerOff(self): pass

    _keep = [Users(), Sessions(), Sddm()]
    for n, o in zip(("userModel", "sessionModel", "sddm"), _keep):
        v.rootContext().setContextProperty(n, o)
v.setSource(QUrl.fromLocalFile(src))
for e in v.errors():
    print("QML error:", e.toString())
v.show()
QTimer.singleShot(1500, lambda: (v.grabWindow().save(out), app.quit()))
app.exec()
