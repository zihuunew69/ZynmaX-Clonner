# nucker.spec
from PyInstaller.utils.hooks import collect_all, collect_submodules, collect_data_files

block_cipher = None

curl_datas,    curl_binaries,    curl_hiddenimports    = collect_all('curl_cffi')
cffi_datas,    cffi_binaries,    cffi_hiddenimports    = collect_all('cffi')
discord_datas, discord_binaries, discord_hiddenimports = collect_all('discord')
aiohttp_datas, aiohttp_binaries, aiohttp_hiddenimports = collect_all('aiohttp')
figlet_datas,  figlet_binaries,  figlet_hiddenimports  = collect_all('pyfiglet')

all_datas = (
    [('replicator.py', '.')]
    + curl_datas
    + cffi_datas
    + discord_datas
    + aiohttp_datas
    + figlet_datas
    + collect_data_files('pyfiglet', includes=['**/*'])
)

all_binaries = (
    curl_binaries
    + cffi_binaries
    + discord_binaries
    + aiohttp_binaries
    + figlet_binaries
)

all_hidden = (
    curl_hiddenimports
    + cffi_hiddenimports
    + discord_hiddenimports
    + aiohttp_hiddenimports
    + figlet_hiddenimports
    + collect_submodules('curl_cffi')
    + collect_submodules('cffi')
    + collect_submodules('discord')
    + collect_submodules('aiohttp')
    + collect_submodules('pyfiglet')
    + [
        'cffi',
        '_cffi_backend',
        'curl_cffi',
        'curl_cffi.requests',
        'curl_cffi.const',
        'discord',
        'discord.http',
        'discord.abc',
        'discord.gateway',
        'discord.state',
        'discord.utils',
        'aiohttp',
        'asyncio',
        'rich',
        'rich.console',
        'rich.panel',
        'rich.table',
        'rich.progress',
        'rich.live',
        'rich.spinner',
        'rich.text',
        'rich.columns',
        'rich.align',
        'rich.box',
        'pyfiglet',
        'pyfiglet.fonts',
        'colorama',
        'replicator',
        'pygame',
        'psutil',
        'xml',
        'xml.etree',
        'xml.etree.ElementTree',
        'plistlib',
        'pkg_resources',
    ]
)

a = Analysis(
    ['nucker.py'],
    pathex=['.'],
    binaries=all_binaries,
    datas=all_datas,
    hiddenimports=all_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ZynmaX_Clonner',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Change to 'logo.ico' if you have one
)
