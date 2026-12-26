"""Install Stage Manager shortcuts for the current Windows user only."""
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent

def main():
    if os.name != 'nt':
        raise SystemExit('Run this installer on Windows from the Stage Manager project.')
    target = ROOT / '.venv/Scripts/pythonw.exe'
    launcher = ROOT / 'stage_manager_launch.pyw'
    icon = ROOT / 'assets/stage-manager.ico'
    for path in (target, launcher, icon, ROOT / 'the_stage_manager/gui.py'):
        if not path.is_file():
            raise SystemExit(f'Missing required file: {path}')
    env = os.environ.copy()
    env.update(STAGE_SHORTCUT_ROOT=str(ROOT), STAGE_SHORTCUT_TARGET=str(target),
               STAGE_SHORTCUT_LAUNCHER=str(launcher), STAGE_SHORTCUT_ICON=str(icon))
    script = r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
$target = $env:STAGE_SHORTCUT_TARGET
$argsText = '"' + $env:STAGE_SHORTCUT_LAUNCHER + '"'
$folders = @([Environment]::GetFolderPath('Programs'),
             [Environment]::GetFolderPath('DesktopDirectory'))
foreach ($folder in $folders) {
    if ([string]::IsNullOrWhiteSpace($folder) -or -not (Test-Path -LiteralPath $folder)) {
        throw 'Windows shortcut folder was not found.'
    }
    $path = Join-Path $folder 'The Stage Manager.lnk'
    $shortcut = $shell.CreateShortcut($path)
    if ((Test-Path -LiteralPath $path) -and
        ($shortcut.TargetPath -ne $target -or $shortcut.Arguments -ne $argsText)) {
        throw "A different shortcut already exists: $path. Rename it before installing."
    }
    $shortcut.TargetPath = $target
    $shortcut.Arguments = $argsText
    $shortcut.WorkingDirectory = $env:STAGE_SHORTCUT_ROOT
    $shortcut.IconLocation = $env:STAGE_SHORTCUT_ICON + ',0'
    $shortcut.Description = 'The Stage Manager - local resource dashboard'
    $shortcut.Save()
    Write-Output "Created: $path"
}
"""
    subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
                   env=env, check=True)
    print('Done. Search Start for The Stage Manager.')

if __name__ == '__main__':
    main()
