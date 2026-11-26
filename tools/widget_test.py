#!/usr/bin/env python3
"""One window with every common widget, for screenshotting the Kvantum theme."""
import sys
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import *

app = QApplication(sys.argv)
w = QMainWindow()
w.setWindowTitle("XP Luna widget test")
m = w.menuBar()
for t in ("File", "Edit", "View", "Favorites", "Tools", "Help"):
    mm = m.addMenu(t)
    mm.addAction("Open..."); mm.addAction("Save"); mm.addSeparator(); mm.addAction("Exit")
tb = w.addToolBar("main")
for t in ("Back", "Forward", "Search", "Folders"):
    tb.addAction(app.style().standardIcon(QStyle.StandardPixmap.SP_DirIcon), t)

c = QWidget(); g = QGridLayout(c)
box = QGroupBox("Buttons"); v = QVBoxLayout(box)
b = QPushButton("OK"); b.setDefault(True); v.addWidget(b)
v.addWidget(QPushButton("Cancel"))
d = QPushButton("Disabled"); d.setEnabled(False); v.addWidget(d)
t = QPushButton("Toggled"); t.setCheckable(True); t.setChecked(True); v.addWidget(t)
g.addWidget(box, 0, 0)

box = QGroupBox("Checks"); v = QVBoxLayout(box)
for txt, st in (("Unchecked", 0), ("Checked", 2), ("Partial", 1)):
    cb = QCheckBox(txt); cb.setTristate(True); cb.setCheckState(Qt.CheckState(st)); v.addWidget(cb)
r1 = QRadioButton("Radio on"); r1.setChecked(True); v.addWidget(r1); v.addWidget(QRadioButton("Radio off"))
x = QCheckBox("Disabled"); x.setChecked(True); x.setEnabled(False); v.addWidget(x)
g.addWidget(box, 0, 1)

box = QGroupBox("Inputs"); v = QVBoxLayout(box)
v.addWidget(QLineEdit("Text field"))
cbx = QComboBox(); cbx.addItems(["Combo box", "Two"]); v.addWidget(cbx)
sp = QSpinBox(); sp.setValue(42); v.addWidget(sp)
pb = QProgressBar(); pb.setValue(60); v.addWidget(pb)
sl = QSlider(Qt.Orientation.Horizontal); sl.setValue(40); v.addWidget(sl)
g.addWidget(box, 0, 2)

tabs = QTabWidget()
tw = QTreeWidget(); tw.setHeaderLabels(["Name", "Size", "Type"])
for i in range(30):
    it = QTreeWidgetItem(tw, [f"Folder {i}", f"{i*3} KB", "File Folder"])
    QTreeWidgetItem(it, ["child.txt", "1 KB", "Text Document"])
tw.setCurrentItem(tw.topLevelItem(2))
tabs.addTab(tw, "General"); tabs.addTab(QTextEdit("lorem " * 400), "Sharing"); tabs.addTab(QWidget(), "Security")
g.addWidget(tabs, 1, 0, 1, 3)
hs = QScrollBar(Qt.Orientation.Horizontal); g.addWidget(hs, 2, 0, 1, 3)
w.setCentralWidget(c)
w.statusBar().showMessage("Ready")
w.resize(720, 560)
w.show()
if "--menu" in sys.argv:
    from PyQt6.QtCore import QTimer
    QTimer.singleShot(800, lambda: m.actions()[0].menu().popup(w.mapToGlobal(m.geometry().bottomLeft())))
if "--shot" in sys.argv:
    from PyQt6.QtCore import QTimer
    out = sys.argv[sys.argv.index("--shot") + 1]
    QTimer.singleShot(1500, lambda: (w.grab().save(out), app.quit()))
app.exec()
