import tempfile,sys,subprocess
from pathlib import Path
from unittest.mock import patch
from PySide6.QtWidgets import QApplication,QFileDialog
app=QApplication([])
from wisperlocal.history import History
from wisperlocal.history_window import HistoryWindow
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'data/h.json'
 h=History(p)
 h.add('Bring milk')
 h.add('Claude test')
 with patch('os.replace',side_effect=OSError('simulated')):
  h.add('unsaved')
 assert h.save_error and len(History(p).entries())==2
 win=HistoryWindow(History(p));win.refresh()
 win.search.setText('cLaUdE')
 assert win.listing.count()==1
 out=Path(d)/'a.txt'
 with patch.object(QFileDialog,'getSaveFileName',return_value=(str(out),'')):win._export()
 assert out.read_text()=='Claude test'
 win.search.setText('not found')
 assert not win.copy_btn.isEnabled()
 print('WisperLocal PASS')
