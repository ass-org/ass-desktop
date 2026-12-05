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

from manage_lib.ass_runtime import (
    audit_steamrt_bundle,
    prepare_ass_targets,
    stage_data_tree,
    stage_ffmpeg_runtime,
    stage_sdl_runtime,
    stage_shadercross_runtime,
)
from manage_lib.build_helpers import (
    build_output_dir,
    configure_native_project,
    copy_file_to,
    doctor_native_project,
    find_built_artifact,
    get_project_install_dir,
    host_arch_subdir,
    install_distro_project,
    make_native_project,
    resolve_dep_dir,
)
from manage_lib.l10n import compile_locales
from manage_lib.utils import get_project_dirname, run_cmd

logger = logging.getLogger(__name__)

TARGETS = [
    {
        "name": "ass-engine",
        "kind": "shared_lib",
        "sources": ["src/engine/engine_core.c"],
        "include_dirs": ["meta", "../ass-sdk/include"],
        "defines": ["ASS_ENGINE_BUILD=1"],
        "frameworks": ["SDL3"],
        "visibility_hidden": True,
    },
    {
        "name": "ass-ui",
        "kind": "shared_lib",
        "sources": ["src/ui/i18n.c"],
        "include_dirs": ["meta", "../ass-sdk/include"],
        "defines": ["ASS_UI_BUILD=1"],
        "frameworks": ["SDL3"],
        "depends_on": ["ass-engine"],
        "visibility_hidden": True,
    },
    {
        "name": "ass",
        "kind": "exe",
        "sources": ["src/app/main.c"],
        "include_dirs": ["meta", "../ass-sdk/include"],
        "frameworks": ["SDL3"],
        "depends_on": ["ass-engine", "ass-ui"],
    },
]


def do_doctor(context, proj, proj_dir: Path) -> None:
    doctor_native_project(context, proj, extra_win32=["dxc"])


def do_configure(context, proj, proj_dir: Path) -> None:
    configure_native_project(context, proj, proj_dir, TARGETS, target_enricher=prepare_ass_targets)


def _stage_desktop_runtime(context, proj_dir: Path, dst_dir: Path, *, include_dev_mods: bool = False) -> None:
    """Stage runtime companions, shipped SDL3/FFmpeg/shadercross, data, assets, and mods into dst_dir."""
    stage_sdl_runtime(context, dst_dir)
    stage_ffmpeg_runtime(context, dst_dir)
    stage_shadercross_runtime(context, dst_dir)
    stage_data_tree(proj_dir / "data", dst_dir, create_portable_marker=(context.options.dist == "portable"))
    compile_locales(proj_dir / "data" / "locale", dst_dir / "data" / "locale")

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

    # Stage mods (skipping distributable=false mods in release installs, optionally staging them in dev builds)
    arch = host_arch_subdir(context)
    for mod_name, mod_proj in context.manifest.projects.items():
        if mod_proj.type != "mod":
            continue
        if not mod_proj.distributable and not include_dev_mods:
            logger.info(f"[desktop] Skipping non-distributable mod '{mod_name}'")
            continue
        mod_src = resolve_dep_dir(context, mod_name)
        mod_dst = dst_dir / "data" / "mods" / get_project_dirname(mod_name)
        if mod_src and mod_src.is_dir() and (mod_src / arch).is_dir():
            if mod_dst.exists():
                shutil.rmtree(mod_dst)
            shutil.copytree(mod_src, mod_dst, symlinks=True)
            logger.info(f"[desktop] Staged mod '{mod_name}' -> {mod_dst}")
        elif include_dev_mods:
            mod_ws = context.paths.workspace_dir / get_project_dirname(mod_name)
            if mod_ws.is_dir():
                built = find_built_artifact(context, mod_ws, mod_name.replace("-", "_"), kind="shared_lib")
                if built.is_file():
                    copy_file_to(built, mod_dst / arch)
                    logger.info(f"[desktop] Staged dev mod '{mod_name}' -> {mod_dst / arch}")


def do_make(context, proj, proj_dir: Path) -> None:
    make_native_project(context, proj, proj_dir)
    # Post-build staging into build dir so the app can be launched directly during edit-run cycles
    _stage_desktop_runtime(context, proj_dir, build_output_dir(context, proj_dir), include_dev_mods=True)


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

    # Install main 'ass' binary and internal shared libraries (libass-engine, libass-ui)
    ass_bin = find_built_artifact(context, proj_dir, "ass", kind="exe")
    copy_file_to(ass_bin, inst_dir)
    for lib_name in ("ass-engine", "ass-ui"):
        lib_src = find_built_artifact(context, proj_dir, lib_name, kind="shared_lib")
        if lib_src.is_file():
            copy_file_to(lib_src, inst_dir)
    _stage_desktop_runtime(context, proj_dir, inst_dir, include_dev_mods=False)
    if context.host.sys_platform == "steamrt":
        audit_steamrt_bundle(inst_dir)
