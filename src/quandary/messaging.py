# Copyright (C) 2022-26, Steven Cooper
#
# This file is part of Quandary.
#
# Quandary is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Quandary is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Quandary.  If not, see <https://www.gnu.org/licenses/>.

import os
import sys


def info(*messages: str):
    """
    Display error messages.

    Args:
        messages: error messages
    """
    for message in messages:
        sys.stdout.write(f'{message}{os.linesep}')


def error(*messages: str):
    """
    Display error messages.

    Args:
        messages: error messages
    """
    for message in messages:
        sys.stderr.write(f'ERROR: {message}{os.linesep}')


def critical_error(*messages: str):
    """
    Display critical error messages and exit.

    Args:
        messages: error messages
    """
    for message in messages:
        sys.stderr.write(f'CRITICAL: {message}{os.linesep}')
