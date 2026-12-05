# ASS (Advanced Streaming Software) - meson linux-only builds (see NOTE)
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

# NOTE: Meson is used exclusively for Linux builds.
# Windows builds use MSBuild / Visual Studio (build-win/ass.sln).
# macOS builds use native Xcode project (build-mac/ass.xcodeproj).

project(
  'ass',
  ['c', 'cpp'],
  version: files('VERSION'),
  default_options: ['c_std=gnu11', 'cpp_std=c++17', 'warning_level=2'],
)

if host_machine.system() != 'linux'
  error('Meson build is supported exclusively on Linux.')
endif

fs = import('fs')
sdl3_dep = dependency('sdl3', required: true)
if fs.is_dir('../ass-sdk/include')
  sdk_inc_path = '../ass-sdk/include'
elif fs.is_dir('../installs/ass-sdk/include')
  sdk_inc_path = '../installs/ass-sdk/include'
else
  sdk_inc_path = '../prebuilts/ass-sdk/include'
endif
project_inc = include_directories('meta', sdk_inc_path)

dev_args = []
if get_option('debug')
  dev_args += ['-DASS_DEV_BUILD=1']
endif

ass_engine_lib = shared_library(
  'ass-engine',
  ['src/engine/engine_core.c'],
  include_directories: project_inc,
  c_args: ['-D_GNU_SOURCE', '-DASS_ENGINE_BUILD=1'] + dev_args,
  dependencies: [sdl3_dep],
  gnu_symbol_visibility: 'hidden',
  build_rpath: '$ORIGIN',
  install: true,
)

ass_ui_lib = shared_library(
  'ass-ui',
  ['src/ui/i18n.c'],
  include_directories: project_inc,
  c_args: ['-D_GNU_SOURCE', '-DASS_UI_BUILD=1'] + dev_args,
  link_with: [ass_engine_lib],
  dependencies: [sdl3_dep],
  gnu_symbol_visibility: 'hidden',
  build_rpath: '$ORIGIN',
  install: true,
)

ass_exe = executable(
  'ass',
  ['src/app/main.c'],
  include_directories: project_inc,
  c_args: ['-D_GNU_SOURCE'] + dev_args,
  link_with: [ass_engine_lib, ass_ui_lib],
  dependencies: [sdl3_dep],
  build_rpath: '$ORIGIN',
  install: true,
)

test('version', ass_exe, args: ['--version'])
test('self_test', ass_exe, args: ['--self-test'])
