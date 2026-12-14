from wisperlocal.formatting import correct,corrections
from wisperlocal.settings_window import SettingsWindow
from wisperlocal.config import Config
from PySide6.QtWidgets import QApplication,QInputDialog
from unittest.mock import patch
app=QApplication([])
rules="study easy => StudyEasy\nstudy => Learn\nLearn => NEW"
assert correct("STUDY easy, study! studying",rules)=="StudyEasy, Learn! studying"
win=SettingsWindow(Config())
with patch.object(QInputDialog,'getMultiLineText',return_value=(rules,True)):win.rules_button.click()
assert win.rules==rules
print('Personal corrections PASS')
