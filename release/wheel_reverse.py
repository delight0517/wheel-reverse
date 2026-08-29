#!/usr/bin/env python
# -*- coding: utf-8 -*-
# WheelReverse - 마우스 휠 방향 전역 반전 (Windows)
#
# 윈도우 기본 설정(레지스트리 FlipFlopWheel)으로는 즉시/전역 반전이 안 되거나
# 재부팅이 필요해서, 검증된 오픈소스 scroll_hook.dll (WH_MOUSE 전역 훅)을
# 로드해 휠 델타 부호를 실시간 반전시킵니다. 관리자 권한 불필요.
#
# 만든이: 박새로이 (Baksaeroyi) / 로간 (GeunHu Kim)
#   "내가 안 해도 되게" - 반복 작업은 자동화로.
#   https://github.com/baksaeroyi/wheel-reverse
#
# 사용법:
#   - 트레이 아이콘 우클릭: 반전 켜기/끄기, 시작프로그램 등록/해제, 종료
#   - 좌클릭: 반전 즉시 토글
#   --debug : debug.log 기록
import os, sys, ctypes
from ctypes import wintypes

APP_NAME = "WheelReverse"
DEBUG = "--debug" in sys.argv

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
shell32 = ctypes.windll.shell32

NOTIFYICONDATA_V2_SIZE = ctypes.sizeof(ctypes.c_uint) * 0  # placeholder; we build struct below

# ---- scroll_hook.dll ----
def _dll_path():
    here = os.path.dirname(os.path.abspath(sys.argv[0]))
    cands = [os.path.join(here, "scroll_hook.dll")]
    # PyInstaller onefile: dll 이 _MEIPASS 임시 폴더에 풀림
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", here)
        cands.insert(0, os.path.join(base, "scroll_hook.dll"))
    cands.append(os.path.join(here, "dl", "natural", "scroll_hook.dll"))
    for cand in cands:
        if os.path.exists(cand):
            return cand
    return None

_dll = None
_installed = False

def load_dll():
    global _dll
    if _dll is not None:
        return _dll
    p = _dll_path()
    if not p:
        raise FileNotFoundError("scroll_hook.dll 을 찾을 수 없습니다 (exe 옆에 두세요)")
    _dll = ctypes.WinDLL(p, use_last_error=True)
    _dll.install_hook.restype = ctypes.c_int
    _dll.install_hook.argtypes = []
    _dll.uninstall_hook.restype = ctypes.c_int
    _dll.uninstall_hook.argtypes = []
    return _dll

def install():
    global _installed
    if _installed:
        return True
    d = load_dll()
    if d.install_hook():
        _installed = True
        log("hook installed")
        return True
    log("hook install FAILED err=%s" % ctypes.get_last_error())
    return False

def uninstall():
    global _installed
    if _dll is not None:
        _dll.uninstall_hook()
    _installed = False
    log("hook uninstalled")
    return True

def log(msg):
    if DEBUG:
        try:
            # cwd 기준 (EXE 는 _MEIPASS 에 풀리므로 cwd 로 고정)
            p = os.path.join(os.getcwd(), "debug.log")
            with open(p, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except Exception:
            pass

# ---- 트레이 아이콘 (순수 ctypes) ----
WM_TRAYICON = 0x0400 + 1  # WM_USER+1
WM_COMMAND = 0x0111
WM_DESTROY = 0x0002
WM_RBUTTONUP = 0x0205
WM_LBUTTONUP = 0x0202
TPM_LEFTALIGN = 0x0000
TPM_RIGHTBUTTON = 0x0020

IDI_APPLICATION = 32512
NIF_MESSAGE = 0x01
NIF_ICON = 0x02
NIF_TIP = 0x04
NIM_ADD = 0x00
NIM_MODIFY = 0x01
NIM_DELETE = 0x02

class NOTIFYICONDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON),
        ("szTip", wintypes.WCHAR * 128),
    ]

WNDPROC = ctypes.WINFUNCTYPE(
    ctypes.c_long, wintypes.HWND, ctypes.c_uint, ctypes.c_size_t, ctypes.c_size_t)

class WNDCLASS(ctypes.Structure):
    _fields_ = [
        ("style", ctypes.c_uint),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", ctypes.c_void_p),
        ("hCursor", ctypes.c_void_p),
        ("hbrBackground", ctypes.c_void_p),
        ("lpszMenuName", ctypes.c_wchar_p),
        ("lpszClassName", ctypes.c_wchar_p),
    ]

class MSG(ctypes.Structure):
    _fields_ = [
        ("hWnd", wintypes.HWND), ("message", ctypes.c_uint),
        ("wParam", wintypes.WPARAM), ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD), ("pt", wintypes.POINT),
    ]

user32.RegisterClassW.restype = ctypes.c_ushort
user32.RegisterClassW.argtypes = [ctypes.c_void_p]
user32.CreateWindowExW.restype = wintypes.HWND
user32.CreateWindowExW.argtypes = [wintypes.DWORD, ctypes.c_wchar_p, ctypes.c_wchar_p,
    wintypes.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, ctypes.c_void_p]
user32.DefWindowProcW.restype = ctypes.c_long
user32.DefWindowProcW.argtypes = [wintypes.HWND, ctypes.c_uint, ctypes.c_size_t, ctypes.c_size_t]
shell32.Shell_NotifyIconW.restype = ctypes.c_bool
shell32.Shell_NotifyIconW.argtypes = [ctypes.c_ulong, ctypes.c_void_p]
user32.LoadIconW.restype = ctypes.c_void_p
user32.LoadIconW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
user32.GetCursorPos.restype = ctypes.c_bool
user32.GetCursorPos.argtypes = [ctypes.c_void_p]
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.TrackPopupMenu.restype = ctypes.c_uint
user32.TrackPopupMenu.argtypes = [wintypes.HMENU, ctypes.c_uint, ctypes.c_int, ctypes.c_int,
    ctypes.c_int, wintypes.HWND, ctypes.c_void_p]
user32.CreatePopupMenu.restype = wintypes.HMENU
user32.CreatePopupMenu.argtypes = []
user32.AppendMenuW.restype = ctypes.c_bool
user32.AppendMenuW.argtypes = [wintypes.HMENU, ctypes.c_uint, wintypes.UINT, ctypes.c_void_p]
user32.DestroyMenu.argtypes = [wintypes.HMENU]
user32.GetMessageW.restype = ctypes.c_long
user32.GetMessageW.argtypes = [ctypes.c_void_p, wintypes.HWND, ctypes.c_uint, ctypes.c_uint]
user32.TranslateMessage.argtypes = [ctypes.c_void_p]
user32.DispatchMessageW.restype = ctypes.c_long
user32.DispatchMessageW.argtypes = [ctypes.c_void_p]
user32.PostQuitMessage.argtypes = [ctypes.c_int]

# Regsitry (순수 ctypes)
HKEY_CURRENT_USER = 0x80000001
KEY_SET_VALUE = 0x00020002
REG_SZ = 1
kernel32.RegOpenKeyExW.restype = ctypes.c_long
kernel32.RegOpenKeyExW.argtypes = [ctypes.c_ulong, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p]
kernel32.RegSetValueExW.restype = ctypes.c_long
kernel32.RegSetValueExW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint]
kernel32.RegDeleteValueW.restype = ctypes.c_long
kernel32.RegDeleteValueW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
kernel32.RegCloseKey.argtypes = [ctypes.c_void_p]

MF_STRING = 0x0000
MF_SEPARATOR = 0x0800

hwnd = None
tray_added = False

def _tip():
    return ("%s - 휠 반전 %s" % (APP_NAME, "ON" if _installed else "OFF"))[:127]

def update_tip():
    if not tray_added:
        return
    nid = NOTIFYICONDATA()
    nid.cbSize = ctypes.sizeof(NOTIFYICONDATA)
    nid.hWnd = hwnd
    nid.uID = 1
    nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
    nid.uCallbackMessage = WM_TRAYICON
    nid.hIcon = user32.LoadIconW(None, ctypes.c_void_p(IDI_APPLICATION))
    nid.szTip = _tip()
    shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))

def add_tray():
    global tray_added
    nid = NOTIFYICONDATA()
    nid.cbSize = ctypes.sizeof(NOTIFYICONDATA)
    nid.hWnd = hwnd
    nid.uID = 1
    nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
    nid.uCallbackMessage = WM_TRAYICON
    nid.hIcon = user32.LoadIconW(None, ctypes.c_void_p(IDI_APPLICATION))
    nid.szTip = _tip()
    shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid))
    tray_added = True

def wnd_proc(hWnd, msg, wParam, lParam):
    if msg == WM_TRAYICON:
        if lParam == WM_RBUTTONUP:
            show_menu()
            return 0
        if lParam == WM_LBUTTONUP:
            toggle()
            return 0
    if msg == WM_COMMAND:
        cmd = wParam & 0xFFFF
        if cmd == 1024: toggle()
        elif cmd == 1025: install_startup()
        elif cmd == 1026: uninstall_startup()
        elif cmd == 1027: user32.PostQuitMessage(0)
        return 0
    if msg == WM_DESTROY:
        user32.PostQuitMessage(0)
        return 0
    # 기본 처리 위임 없이 0 반환 (트레이 전용 윈도우이므로 안전)
    return 0

def toggle():
    global _installed
    if _installed:
        uninstall()
    else:
        install()
    update_tip()

def show_menu():
    m = user32.CreatePopupMenu()
    user32.AppendMenuW(m, MF_STRING, 1024,
        "휠 반전 %s (좌클릭)" % ("끄기" if _installed else "켜기"))
    user32.AppendMenuW(m, MF_STRING, 1025, "시작프로그램 등록")
    user32.AppendMenuW(m, MF_STRING, 1026, "시작프로그램 해제")
    user32.AppendMenuW(m, MF_SEPARATOR, 0, "")
    user32.AppendMenuW(m, MF_STRING, 1027, "종료")
    pt = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    user32.SetForegroundWindow(hwnd)
    user32.TrackPopupMenu(m, TPM_LEFTALIGN | TPM_RIGHTBUTTON, pt.x, pt.y, 0, hwnd, None)
    user32.DestroyMenu(m)

def setup_window():
    global hwnd
    hinst = kernel32.GetModuleHandleW(None)
    wc = WNDCLASS()
    wc.lpszClassName = "WheelReverseClass"
    wc.lpfnWndProc = WNDPROC(wnd_proc)
    wc.hInstance = hinst
    reg = user32.RegisterClassW(ctypes.byref(wc))
    hwnd = user32.CreateWindowExW(0, "WheelReverseClass", APP_NAME, 0, 0, 0, 0, 0,
        None, None, hinst, None)
    add_tray()

# ---- 시작프로그램 ----
def install_startup():
    try:
        exe = os.path.abspath(sys.argv[0])
        val = '"%s"' % exe
        hkey = ctypes.c_void_p()
        rc = kernel32.RegOpenKeyExW(HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run", 0, KEY_SET_VALUE, ctypes.byref(hkey))
        if rc != 0:
            log("RegOpenKey failed rc=%s" % rc); return
        kernel32.RegSetValueExW(hkey, APP_NAME, 0, REG_SZ,
            ctypes.c_wchar_p(val), (len(val) + 1) * 2)
        kernel32.RegCloseKey(hkey)
        log("startup installed: %s" % exe)
    except Exception as e:
        log("startup install err: %s" % e)

def uninstall_startup():
    try:
        hkey = ctypes.c_void_p()
        rc = kernel32.RegOpenKeyExW(HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run", 0, KEY_SET_VALUE, ctypes.byref(hkey))
        if rc != 0:
            log("RegOpenKey failed rc=%s" % rc); return
        kernel32.RegDeleteValueW(hkey, APP_NAME)
        kernel32.RegCloseKey(hkey)
        log("startup removed")
    except Exception as e:
        log("startup remove err: %s" % e)

def main():
    log("=== WheelReverse start (pid=%s) ===" % os.getpid())
    setup_window()
    install()
    update_tip()
    if "--install" in sys.argv: install_startup()
    if "--remove" in sys.argv: uninstall_startup()
    msg = MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))
    uninstall()
    if tray_added:
        nid = NOTIFYICONDATA()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATA)
        nid.hWnd = hwnd; nid.uID = 1
        shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(nid))
    log("=== WheelReverse exit ===")

if __name__ == "__main__":
    main()
