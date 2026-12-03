"""Control the Flow AI Tools's window order without changing keyboard focus.

Version: 1.29.0
Last Updated: 2026-11-25
"""

import ctypes
import os
from ctypes import wintypes

try:
    from PySide6 import QtCore
except ImportError:
    from PySide2 import QtCore

__version__ = SCRIPT_VERSION = "1.29.0"

MAX_ONLY = "max"
ALL_WINDOWS = "all"

_user32 = ctypes.WinDLL("user32")
_user32.GetForegroundWindow.argtypes = ()
_user32.GetForegroundWindow.restype = wintypes.HWND
_user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
_user32.GetWindowThreadProcessId.restype = wintypes.DWORD
_user32.GetWindowLongW.argtypes = (wintypes.HWND, ctypes.c_int)
_user32.GetWindowLongW.restype = wintypes.LONG
_user32.GetWindow.argtypes = (wintypes.HWND, wintypes.UINT)
_user32.GetWindow.restype = wintypes.HWND
_user32.IsWindowEnabled.argtypes = (wintypes.HWND,)
_user32.IsWindowEnabled.restype = wintypes.BOOL
_user32.SetWindowPos.argtypes = (wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, wintypes.UINT)
_user32.SetWindowPos.restype = wintypes.BOOL

_GWL_EXSTYLE = -20
_WS_EX_TOPMOST = 0x0008
_GW_HWNDPREV = 3
_GW_OWNER = 4
_HWND_TOPMOST = -1
_HWND_NOTOPMOST = -2
_SWP_NOSIZE = 0x0001
_SWP_NOMOVE = 0x0002
_SWP_NOACTIVATE = 0x0010
_SWP_NOOWNERZORDER = 0x0200


def _is_topmost(hwnd):
    return bool(_user32.GetWindowLongW(hwnd, _GWL_EXSTYLE) & _WS_EX_TOPMOST)


def _place_window(hwnd, after):
    flags = _SWP_NOSIZE | _SWP_NOMOVE | _SWP_NOACTIVATE | _SWP_NOOWNERZORDER
    _user32.SetWindowPos(hwnd, after, 0, 0, 0, 0, flags)


def _is_above(window, hwnd):
    while hwnd := _user32.GetWindow(hwnd, _GW_HWNDPREV):
        if hwnd == window:
            return True
    return False


def _is_owned_by(window, hwnd):
    while window := _user32.GetWindow(window, _GW_OWNER):
        if window == hwnd:
            return True
    return False


class HubWindowPin(QtCore.QObject):
    def __init__(self, window, mode):
        super().__init__(window)
        self.window = window
        self.mode = mode if mode in (MAX_ONLY, ALL_WINDOWS) else MAX_ONLY
        self._pid = os.getpid()
        self._timer = QtCore.QTimer(self, interval=100)
        self._timer.timeout.connect(self._sync_order)

    def set_mode(self, mode):
        self.mode = mode
        if self.window.isVisible():
            self.start()

    def start(self):
        self._sync_order()
        if self.mode == MAX_ONLY:
            self._timer.start()
        else:
            self._timer.stop()

    def stop(self):
        self._timer.stop()

    def _sync_order(self):
        hwnd = int(self.window.winId())
        topmost = _is_topmost(hwnd)
        if self.mode == ALL_WINDOWS:
            if not topmost:
                _place_window(hwnd, _HWND_TOPMOST)
            return

        foreground = _user32.GetForegroundWindow()
        if not foreground:
            return
        pid = wintypes.DWORD()
        _user32.GetWindowThreadProcessId(foreground, ctypes.byref(pid))
        owner = _user32.GetWindow(hwnd, _GW_OWNER)

        # A disabled Max owner means a modal dialog needs to stay reachable.
        if (pid.value == self._pid and _user32.IsWindowEnabled(hwnd)
                and (not owner or _user32.IsWindowEnabled(owner))):
            if not topmost or (foreground != hwnd and _is_topmost(foreground)
                               and not _is_owned_by(foreground, hwnd)
                               and _is_above(foreground, hwnd)):
                _place_window(hwnd, _HWND_TOPMOST)
        elif topmost:
            # HWND_NOTOPMOST alone would leave the Hub ahead of the active app.
            after = (_HWND_NOTOPMOST if foreground == hwnd or _is_topmost(foreground)
                     or _is_owned_by(foreground, hwnd) else foreground)
            _place_window(hwnd, after)
