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
  version: run_command('scripts/get_version.sh', check: true).stdout().strip(),
  default_options: ['c_std=gnu11', 'cpp_std=c++17', 'warning_level=2'],
)

if host_machine.system() != 'linux'
  error('Meson build is supported exclusively on Linux. For macOS, use native Xcode (build-mac/ass.xcodeproj). For Windows, use MSBuild (build-win/ass.sln).')
endif


cc = meson.get_compiler('c')
sdl3_dep = dependency('sdl3', required: true)

project_inc = include_directories('meta')

dev_args = []
if get_option('debug')
  dev_args += ['-DASS_DEV_BUILD=1']
endif

executable(
  'ass',
  [
    'src/app/main.c',
  ],
  include_directories: project_inc,
  c_args: ['-D_GNU_SOURCE'] + dev_args,
  dependencies: [sdl3_dep],
)
