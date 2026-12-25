"""Start rqt_tf_tree, enlarge its window, refresh the graph and save the window as PNG.

Usage: python3 rqt_tf_shot.py OUTPUT.png [--ros-args -p use_sim_time:=true]
Only the rqt window is captured (QWidget.grab), not the desktop.
"""
import sys

from python_qt_binding.QtCore import QTimer
from python_qt_binding.QtWidgets import QApplication, QPushButton
from rqt_gui.main import Main

OUT = sys.argv.pop(1)


def click(name):
    for w in QApplication.instance().allWidgets():
        if isinstance(w, QPushButton) and w.objectName() == name:
            w.pressed.emit()


def windows():
    return [w for w in QApplication.instance().topLevelWidgets()
            if w.isVisible() and w.width() > 200]


def enlarge():
    for w in windows():
        w.resize(1600, 900)
    click('refresh_graph_push_button')
    QTimer.singleShot(2500, lambda: click('fit_in_view_push_button'))
    QTimer.singleShot(4500, shoot)


def shoot():
    win = max(windows(), key=lambda w: w.width() * w.height())
    ok = win.grab().save(OUT)
    print(f'saved={ok} size={win.width()}x{win.height()} -> {OUT}', flush=True)
    QApplication.instance().quit()


class ShotMain(Main):
    def create_application(self, argv):
        app = super().create_application(argv)
        QTimer.singleShot(6000, enlarge)  # let TF data arrive first
        return app


if __name__ == '__main__':
    sys.exit(ShotMain().main(sys.argv, standalone='rqt_tf_tree.tf_tree.RosTfTree'))
