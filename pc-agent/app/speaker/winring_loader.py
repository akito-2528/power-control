from __future__ import annotations

import ctypes
import time
from ctypes import wintypes


PIT_BASE = 1193180
DEVICE_PATH = r"\\.\WinRing0_1_2_0"

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000

FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002

OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x00000080

INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

OLS_TYPE = 40000
METHOD_BUFFERED = 0
FILE_READ_ACCESS = 0x0001
FILE_WRITE_ACCESS = 0x0002


def CTL_CODE(device_type: int, function: int, method: int, access: int) -> int:
    return ((device_type << 16) | (access << 14) | (function << 2) | method)


IOCTL_OLS_READ_IO_PORT_BYTE = CTL_CODE(
    OLS_TYPE, 0x833, METHOD_BUFFERED, FILE_READ_ACCESS
)
IOCTL_OLS_WRITE_IO_PORT_BYTE = CTL_CODE(
    OLS_TYPE, 0x836, METHOD_BUFFERED, FILE_WRITE_ACCESS
)

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

CreateFileW = kernel32.CreateFileW
CreateFileW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.LPVOID,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.HANDLE,
]
CreateFileW.restype = wintypes.HANDLE

DeviceIoControl = kernel32.DeviceIoControl
DeviceIoControl.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.LPVOID,
    wintypes.DWORD,
    wintypes.LPVOID,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    wintypes.LPVOID,
]
DeviceIoControl.restype = wintypes.BOOL

CloseHandle = kernel32.CloseHandle
CloseHandle.argtypes = [wintypes.HANDLE]
CloseHandle.restype = wintypes.BOOL


class OLS_WRITE_IO_PORT_INPUT(ctypes.Structure):
    """
    WinRing0:
        #pragma pack(push, 4)
        typedef struct _OLS_WRITE_IO_PORT_INPUT {
            ULONG PortNumber;
            union {
                ULONG  LongData;
                USHORT ShortData;
                UCHAR  CharData;
            };
        } OLS_WRITE_IO_PORT_INPUT;
    """

    _pack_ = 4
    _fields_ = [
        ("PortNumber", wintypes.ULONG),
        ("Value", wintypes.ULONG),
    ]


assert ctypes.sizeof(OLS_WRITE_IO_PORT_INPUT) == 8, (
    f"Unexpected OLS_WRITE_IO_PORT_INPUT size: {ctypes.sizeof(OLS_WRITE_IO_PORT_INPUT)}"
)


class WinRing0Speaker:
    def __init__(self, device_path: str = DEVICE_PATH):
        self.handle: int | None = None
        self.device_path = device_path

    def init(self, _dll_path_ignored: str | None = None):
        if self.handle not in (None, 0, INVALID_HANDLE_VALUE):
            return

        handle = CreateFileW(
            self.device_path,
            GENERIC_READ | GENERIC_WRITE,
            FILE_SHARE_READ | FILE_SHARE_WRITE,
            None,
            OPEN_EXISTING,
            FILE_ATTRIBUTE_NORMAL,
            None,
        )

        if handle == INVALID_HANDLE_VALUE:
            err = ctypes.get_last_error()
            raise RuntimeError(
                f"CreateFileW failed for {self.device_path}, winerr={err}"
            )

        self.handle = handle

    def open(self):
        self.init()

    def close(self):
        if self.handle not in (None, 0, INVALID_HANDLE_VALUE):
            CloseHandle(self.handle)
        self.handle = None

    def __enter__(self):
        self.init()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def _ensure_open(self):
        if self.handle in (None, 0, INVALID_HANDLE_VALUE):
            raise RuntimeError("Driver handle is not open")

    def read_io_port_byte(self, port: int) -> int:
        self._ensure_open()

        in_port = ctypes.c_uint64(port & 0xFFFFFFFFFFFFFFFF)
        out_value = ctypes.c_uint64(0)
        returned = wintypes.DWORD(0)

        ok = DeviceIoControl(
            self.handle,
            IOCTL_OLS_READ_IO_PORT_BYTE,
            ctypes.byref(in_port),
            ctypes.sizeof(in_port),
            ctypes.byref(out_value),
            ctypes.sizeof(out_value),
            ctypes.byref(returned),
            None,
        )
        if not ok:
            err = ctypes.get_last_error()
            raise RuntimeError(
                f"IOCTL_OLS_READ_IO_PORT_BYTE failed, port=0x{port:X}, winerr={err}"
            )

        return int(out_value.value & 0xFF)

    def write_io_port_byte(self, port: int, value: int):
        self._ensure_open()

        packet = OLS_WRITE_IO_PORT_INPUT()
        packet.PortNumber = port & 0xFFFFFFFF
        packet.Value = value & 0xFF


        out_dummy = OLS_WRITE_IO_PORT_INPUT()
        returned = wintypes.DWORD(0)

        ok = DeviceIoControl(
            self.handle,
            IOCTL_OLS_WRITE_IO_PORT_BYTE,
            ctypes.byref(packet),
            ctypes.sizeof(packet),
            ctypes.byref(out_dummy),
            ctypes.sizeof(out_dummy),
            ctypes.byref(returned),
            None,
        )
        if not ok:
            err = ctypes.get_last_error()
            raise RuntimeError(
                f"IOCTL_OLS_WRITE_IO_PORT_BYTE failed, port=0x{port:X}, value=0x{value & 0xFF:X}, winerr={err}"
            )

    def _speaker_on(self):
        v = self.read_io_port_byte(0x61)
        self.write_io_port_byte(0x61, v | 0x03)

    def _speaker_off(self):
        v = self.read_io_port_byte(0x61)
        self.write_io_port_byte(0x61, v & 0xFC)

    def stop(self):
        self._speaker_off()

    def play_tone(self, freq_hz: int, duration_ms: int):
        if freq_hz <= 0:
            time.sleep(max(duration_ms, 0) / 1000.0)
            return

        divisor = int(PIT_BASE / freq_hz)
        if divisor <= 0 or divisor > 0xFFFF:
            raise ValueError(
                f"Frequency out of range: freq_hz={freq_hz}, divisor={divisor}"
            )

        # PIT channel 2, lobyte/hibyte, mode 3 (square wave)
        self.write_io_port_byte(0x43, 0xB6)
        self.write_io_port_byte(0x42, divisor & 0xFF)
        self.write_io_port_byte(0x42, (divisor >> 8) & 0xFF)

        self._speaker_on()
        try:
            time.sleep(max(duration_ms, 0) / 1000.0)
        finally:
            self._speaker_off()

    def beep(self, freq_hz: int = 1000, duration_ms: int = 200):
        self.play_tone(freq_hz, duration_ms)