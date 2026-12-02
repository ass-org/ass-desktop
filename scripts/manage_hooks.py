# ass-desktop/scripts/manage_hooks.py
import logging
from pathlib import Path

def do_configure(context, proj, proj_dir: Path):
    logging.info(f"Configuration CMake pour {proj.name} dans {proj_dir}")
    # ...

def do_make(context, proj, proj_dir: Path):
    logging.info(f"Compilation de {proj.name}")
    # ...
