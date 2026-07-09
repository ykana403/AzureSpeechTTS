# -*- mode: python ; coding: utf-8 -*-

import os
import sys

python_root = os.path.abspath(sys.base_prefix)


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[
        (os.path.join(python_root, 'DLLs', '_tkinter.pyd'), '.'),
        (os.path.join(python_root, 'DLLs', 'tcl86t.dll'), '.'),
        (os.path.join(python_root, 'DLLs', 'tk86t.dll'), '.'),
    ],
    datas=[
        ('icon', 'icon'),
        (os.path.join(python_root, 'Lib', 'tkinter'), 'tkinter'),
        (os.path.join(python_root, 'tcl'), 'tcl'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.constants',
        'tkinter.filedialog',
        'tkinter.font',
        'tkinter.messagebox',
        'tkinter.ttk',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AzureSpeechTTS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon\\AzureSpeechTTS.ico',
)
