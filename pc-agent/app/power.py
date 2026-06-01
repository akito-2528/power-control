from __future__ import annotations
import ctypes
import subprocess
import sys
from .logger import log

def sleep_pc():
    if sys.platform != "win32":
        raise RuntimeError("sleep is supported only on Windows")
    powrprof = ctypes.WinDLL("PowrProf.dll")
    SetSuspendState = powrprof.SetSuspendState
    SetSuspendState.argtypes = [ctypes.c_bool, ctypes.c_bool, ctypes.c_bool]
    SetSuspendState.restype = ctypes.c_bool
    ok = SetSuspendState(False, False, False)
    if not ok:
        raise RuntimeError("SetSuspendState failed")
    log.info("sleep requested")

def shutdown_pc():
    if sys.platform != "win32":
        raise RuntimeError("shutdown is supported only on Windows")
    subprocess.Popen(["shutdown", "/s", "/t", "0"])
    log.info("shutdown requested")

def reboot_pc():
    if sys.platform != "win32":
        raise RuntimeError("reboot is supported only on Windows")
    subprocess.Popen(["shutdown", "/r", "/t", "0"])
    log.info("reboot requested")
