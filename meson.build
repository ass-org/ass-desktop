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

# NOTE: Meson is used for Linux builds; meta/targets.toml is the single source of truth across all OSes.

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
_manage_py = '../ass/manage.py'
ass_engine_sources = files(run_command('python3', _manage_py, 'targets', 'meta/targets.toml', 'ass-engine', 'linux', check: true).stdout().strip().split('\n'))
ass_ui_sources = files(run_command('python3', _manage_py, 'targets', 'meta/targets.toml', 'ass-ui', 'linux', check: true).stdout().strip().split('\n'))
ass_exe_sources = files(run_command('python3', _manage_py, 'targets', 'meta/targets.toml', 'ass', 'linux', check: true).stdout().strip().split('\n'))

sdl3_dep = dependency('sdl3', required: true)
if fs.is_dir('../ass-sdk/include')
  sdk_inc_path = '../ass-sdk/include'
elif fs.is_dir('../install/ass-sdk/include')
  sdk_inc_path = '../install/ass-sdk/include'
else
  sdk_inc_path = '../prebuilt/ass-sdk/include'
endif
project_inc = include_directories('meta', sdk_inc_path)

dev_args = []
if get_option('debug')
  dev_args += ['-DASS_DEV_BUILD=1']
endif

ass_engine_lib = shared_library(
  'ass-engine',
  ass_engine_sources,
  include_directories: project_inc,
  c_args: ['-D_GNU_SOURCE', '-DASS_ENGINE_BUILD=1'] + dev_args,
  dependencies: [sdl3_dep],
  gnu_symbol_visibility: 'hidden',
  build_rpath: '$ORIGIN',
  install: true,
)

ass_ui_lib = shared_library(
  'ass-ui',
  ass_ui_sources,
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
  ass_exe_sources,
  include_directories: project_inc,
  c_args: ['-D_GNU_SOURCE'] + dev_args,
  link_with: [ass_engine_lib, ass_ui_lib],
  dependencies: [sdl3_dep],
  build_rpath: '$ORIGIN',
  install: true,
)

test('version', ass_exe, args: ['--version'])
test('self_test', ass_exe, args: ['--self-test'])
