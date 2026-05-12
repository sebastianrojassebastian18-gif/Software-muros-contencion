# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('muro1.png', '.'),
        ('muro2.png', '.'),
        ('muro3.png', '.'),
        ('logo.png', '.'),
        ('gavion1.png', '.'),
        ('gavion2.png', '.'),
        ('gavion3.png', '.'),
        ('esquema_tesis.png', '.'),
        ('esquema_tesis_2d.png', '.'),
        ('esquema_tesis_3d.png', '.'),
        ('esquema_tesis_hq.png', '.'),
    ],
    hiddenimports=[],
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
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['logo.ico'],
)
