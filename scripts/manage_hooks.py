# ASS (Advanced Streaming Software) - ass/manage.py per-project hooks (orchestration)
# This file is part of ASS.
#
# ASS is free software: you can redistribute it and/or modify it under the terms of the Affero GNU
# General Public License as published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# ASS is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even
# the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the Affero GNU
# General Public License for more details.
#
# You should have received a copy of the Affero GNU General Public License along with ASS.
# If not, see <https://www.gnu.org/licenses/>
#
# Copyright 2026 ludolpif <ludolpif@ass-project.org> and ASS contributors.

import logging
from pathlib import Path

def do_configure(context, proj, proj_dir: Path):
    logging.info(f"Configuration CMake pour {proj.name} dans {proj_dir}")
    # ...

def do_make(context, proj, proj_dir: Path):
    logging.info(f"Compilation de {proj.name}")
    # ...
