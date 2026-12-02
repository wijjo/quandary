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

"""Quandary data types."""

from dataclasses import dataclass


@dataclass
class Criterion:
    """Parsed criterion data."""
    label: str
    choice_ratings: dict[str, float]


@dataclass
class Quandary:
    """Quandary definition based on the parsed configuration."""
    description: str
    choices: dict[str, str]
    criteria: dict[str, Criterion]
    priority_ratings: dict[str, float]


@dataclass
class ChoiceResult:
    """Choice result, with rating."""
    label: str
    rating: float


@dataclass
class Results:
    """Evaluation results with ranked choice results."""
    choice_rankings: list[ChoiceResult]
