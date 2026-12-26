# The Stage Manager icon and Windows shortcuts

Extract this archive into your existing the_stage_manager repository.
In Git Bash:

    cd ~/Documents/coding_projects/the_stage_manager
    unzip -n ~/Downloads/Stage-Manager-Shortcut.zip -d .
    python install_stage_manager_shortcut.py

The installer uses the existing Python virtual environment and creates a
Start menu and desktop shortcut for the current Windows user. It does not
require administrator rights, change execution policy or install dependencies.
The windowed launcher sets the pink gauge icon on the existing dashboard.

Open Start and search for The Stage Manager. Right-click the shortcut and
choose Pin to Start, or Pin to taskbar (if shown). You can also try right-clicking
the running app's taskbar icon. Windows may group a Python-hosted app with
other Python windows; the exact pinning behavior is not verified on Windows.

This launches the dashboard only; it does not start the API, train a model,
unload any model, or modify other processes. The original GUI source is unchanged.
