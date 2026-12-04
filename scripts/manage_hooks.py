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
    build_output_dir,
    configure_native_project,
    copy_file_to,
    doctor_native_project,
    find_built_artifact,
    get_project_install_dir,
    install_distro_project,
    make_native_project,
    resolve_dep_dir,
    stage_ffmpeg_runtime,
    stage_sdl_runtime,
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


def do_doctor(context, proj, proj_dir: Path) -> None:
    doctor_native_project(context, proj, extra_win32=["dxc"])


def do_configure(context, proj, proj_dir: Path) -> None:
    configure_native_project(context, proj, proj_dir, TARGETS)


def _stage_desktop_runtime(context, dst_dir: Path) -> None:
    """Stage runtime companions, shipped SDL3/FFmpeg, assets, and distributable mods into dst_dir."""
    stage_sdl_runtime(context, dst_dir)
    stage_ffmpeg_runtime(context, dst_dir)

    # Stage companion binaries (ass-tx, ass-tx-ui) from installs/ass-tx, prebuilts/ass-tx, or tx build dir
    tx_dir = resolve_dep_dir(context, "tx")
    ext = ".exe" if context.host.sys_platform == "win32" else ""
    tx_candidates = [tx_dir] if tx_dir else []
    tx_ws = context.paths.workspace_dir / "ass-tx"
    if tx_ws.is_dir():
        tx_candidates.append(build_output_dir(context, tx_ws))
    for cname in (f"ass-tx{ext}", f"ass-tx-ui{ext}"):
        for cand in tx_candidates:
            cpath = cand / cname
            if cpath.is_file():
                copy_file_to(cpath, dst_dir)
                break

    # Stage assets (9slice + fonts) from installs/ass-assets or prebuilts/ass-assets
    assets_dir = resolve_dep_dir(context, "assets")
    if assets_dir:
        for sub in ("9slice", "fonts"):
            src_sub = assets_dir / sub
            if src_sub.is_dir():
                dst_sub = dst_dir / "data" / "assets" / sub
                if dst_sub.exists():
                    shutil.rmtree(dst_sub)
                shutil.copytree(src_sub, dst_sub)

    # Stage distributable mods (skipping distributable=false mods such as mod-skel-source)
    for mod_name, mod_proj in context.manifest.projects.items():
        if mod_proj.type != "mod":
            continue
        if not mod_proj.distributable:
            logger.info(f"[desktop] Skipping non-distributable mod '{mod_name}'")
            continue
        mod_src = resolve_dep_dir(context, mod_name)
        if mod_src and mod_src.is_dir():
            mod_dst = dst_dir / "data" / "mods" / get_project_dirname(mod_name)
            if mod_dst.exists():
                shutil.rmtree(mod_dst)
            shutil.copytree(mod_src, mod_dst, symlinks=True)
            logger.info(f"[desktop] Staged distributable mod '{mod_name}' -> {mod_dst}")


def do_make(context, proj, proj_dir: Path) -> None:
    make_native_project(context, proj, proj_dir)
    # Post-build staging into build dir so the app can be launched directly during edit-run cycles
    _stage_desktop_runtime(context, build_output_dir(context, proj_dir))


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

    # Install main 'ass' binary
    ass_bin = find_built_artifact(context, proj_dir, "ass", kind="exe")
    copy_file_to(ass_bin, inst_dir)
    _stage_desktop_runtime(context, inst_dir)
