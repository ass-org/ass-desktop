# ASS (Advanced Streaming Software) - manage.py per-project hooks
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
import shutil
from pathlib import Path

from manage_lib.build_helpers import (
    configure_native_project,
    copy_file_to,
    find_built_artifact,
    get_project_install_dir,
    install_distro_project,
    make_native_project,
    resolve_dep_dir,
)
from manage_lib.utils import get_project_dirname, run_cmd

logger = logging.getLogger(__name__)

TARGETS = [
    {
        "name": "ass",
        "kind": "exe",
        "sources": ["src/app/main.c"],
        "include_dirs": ["meta", "../ass-sdk/include"],
        "frameworks": ["SDL3"],
    }
]


def do_configure(context, proj, proj_dir: Path) -> None:
    configure_native_project(context, proj, proj_dir, TARGETS)


def do_make(context, proj, proj_dir: Path) -> None:
    make_native_project(context, proj, proj_dir)


def do_test(context, proj, proj_dir: Path) -> None:
    ass_bin = find_built_artifact(context, proj_dir, "ass", kind="exe")
    run_cmd(proj_dir, [ass_bin, "--version"])
    flags = ["--self-test"]
    if getattr(context.options, "without_gpu", False):
        flags.append("--without-gpu")
    run_cmd(proj_dir, [ass_bin, *flags])


def do_install(context, proj, proj_dir: Path) -> None:
    if install_distro_project(context, proj, proj_dir):
        return
    inst_dir = get_project_install_dir(context, proj.name)
    inst_dir.mkdir(parents=True, exist_ok=True)

    # 1. Install main 'ass' binary
    ass_bin = find_built_artifact(context, proj_dir, "ass", kind="exe")
    copy_file_to(ass_bin, inst_dir)

    # 2. Stage companion binaries (ass-tx, ass-tx-ui) from installs/ass-tx or prebuilts/ass-tx
    tx_dir = resolve_dep_dir(context, "tx")
    ext = ".exe" if context.host.sys_platform == "win32" else ""
    if tx_dir:
        for cname in (f"ass-tx{ext}", f"ass-tx-ui{ext}"):
            cpath = tx_dir / cname
            if cpath.is_file():
                copy_file_to(cpath, inst_dir)

    # 2b. Stage 9-slice assets from installs/ass-assets or prebuilts/ass-assets
    assets_dir = resolve_dep_dir(context, "assets")
    if assets_dir and (assets_dir / "9slice").is_dir():
        dst_9slice = inst_dir / "data" / "assets" / "9slice"
        if dst_9slice.exists():
            shutil.rmtree(dst_9slice)
        shutil.copytree(assets_dir / "9slice", dst_9slice)

    # 3. Stage distributable mods (skipping distributable=false mods such as mod-skel-source)
    for mod_name, mod_proj in context.manifest.projects.items():
        if mod_proj.type != "mod":
            continue
        if not mod_proj.distributable:
            logger.info(f"[desktop] Skipping non-distributable mod '{mod_name}'")
            continue
        mod_src = resolve_dep_dir(context, mod_name)
        if mod_src and mod_src.is_dir():
            mod_dst = inst_dir / "data" / "mods" / get_project_dirname(mod_name)
            if mod_dst.exists():
                shutil.rmtree(mod_dst)
            shutil.copytree(mod_src, mod_dst, symlinks=True)
            logger.info(f"[desktop] Staged distributable mod '{mod_name}' -> {mod_dst}")
