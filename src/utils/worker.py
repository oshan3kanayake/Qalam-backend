"""
worker.py
MMMS - Masjid Mahalla Management System
Generic background task worker using QRunnable.
"""

from PyQt6.QtCore import QObject, QRunnable, pyqtSignal, pyqtSlot

class WorkerSignals(QObject):
    """
    Defines the signals available from a running worker thread.
    """
    finished = pyqtSignal()
    error = pyqtSignal(tuple)
    result = pyqtSignal(object)
    progress = pyqtSignal(int)

class Worker(QRunnable):
    """
    Worker thread

    Inherits from QRunnable to handle worker thread setup, signals and wrap-up.

    :param fn: The function callback to run on this worker thread. Supplied args and
                kwargs will be passed through to the runner.
    :type fn: function
    :param args: Arguments to pass to the callback function
    :param kwargs: Keywords to pass to the callback function
    """

    def __init__(self, fn, *args, **kwargs):
        super().__init__()

        # Store constructor arguments (fn, args, kwargs)
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    @pyqtSlot()
    def run(self):
        """
        Initialise the runner function with passed args, kwargs.
        """

        # Retrieve args/kwargs here; and execute
        try:
            result = self.fn(*self.args, **self.kwargs)
        except Exception as e:
            import sys
            import traceback
            exctype, value = sys.exc_info()[:2]
            try:
                self.signals.error.emit((exctype, value, traceback.format_exc()))
            except RuntimeError:
                pass
        else:
            try:
                self.signals.result.emit(result)  # Done
            except RuntimeError:
                pass
        finally:
            try:
                self.signals.finished.emit()  # Done
            except RuntimeError:
                pass
