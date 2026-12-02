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

"""Quandary main."""

from abc import ABC, abstractmethod
from typing import override

from quandary.analysis import resolve_quandary, analyze_stability
from quandary.configuration import parse_configuration_file
from quandary.report import produce_report


import argparse

from .constants import (
    DEFAULT_DECIMAL_PLACES,
    DEFAULT_RANDOM_STEPS,
    DEFAULT_RANDOM_TRIALS,
    DEFAULT_STABILITY_PERCENTAGE,
    DESCRIPTION,
    MAXIMUM_DECIMAL_PLACES,
    MAXIMUM_RANDOM_STEPS,
    MAXIMUM_RANDOM_TRIALS,
    MINIMUM_DECIMAL_PLACES,
    MINIMUM_RANDOM_STEPS,
    MINIMUM_RANDOM_TRIALS,
)
from .messaging import critical_error


class _BaseCLIArgument[Tin, Tout](ABC):

    def __init__(
            self,
            description: str,
            flags: list[str] | None = None,
            default: Tout | None = None,
            action: str | None = None,
            nargs: str | None = None,
    ):
        self.description = description
        self.flags = flags or []
        self.default = default
        self.action = action
        self.nargs = nargs
        help_parts: list[str] = [self.description]
        if self.default is not None:
            help_parts.append(f'(default: {self.default})')
        self.help_string = ' '.join(help_parts)
        self.value_out: Tout | None = None

    @abstractmethod
    def parse(self, value_in: Tin):
        ...

    @property
    def value(self) -> Tout:
        assert self.value_out is not None
        return self.value_out


class _IntCLIArgument(_BaseCLIArgument[str, int]):

    def __init__(
            self,
            description: str,
            flags: list[str] | None = None,
            default: int | None = None,
            maximum: int | None = None,
            minimum: int | None = None,
    ):
        super().__init__(description, flags=flags, default=default)
        self.minimum = minimum
        self.maximum = maximum

    @override
    def parse(self, value_in: str):
        value_out = int(value_in)
        if self.minimum is not None and value_out < self.minimum:
            raise ValueError(f'value must be >= {self.minimum}.')
        if self.maximum is not None and value_out > self.maximum:
            raise ValueError(f'value must be <= {self.maximum}.')
        self.value_out = value_out


class _BoolCLIArgument(_BaseCLIArgument[bool | None, bool]):

    def __init__(
            self,
            description: str,
            flags: list[str] | None = None,
    ):
        super().__init__(description, flags=flags, action='store_true')

    @override
    def parse(self, value_in: bool | None):
        self.value_out = bool(value_in)


class _StringsCLIArgument(_BaseCLIArgument[list[str], list[str]]):

    def __init__(self, description: str):
        super().__init__(description, nargs='+')

    @override
    def parse(self, value_in: list[str]):
        self.value_out = value_in


_CLI_ARGS: dict[str, _BaseCLIArgument] = {
    'DECIMAL_PLACES': _IntCLIArgument(
        description='number of decimal places to display',
        flags=['-p', '--decimal-places'],
        default=DEFAULT_DECIMAL_PLACES,
        minimum=MINIMUM_DECIMAL_PLACES,
        maximum=MAXIMUM_DECIMAL_PLACES,
    ),
    'RANDOM_STEPS': _IntCLIArgument(
        description='number of stability randomization steps',
        flags=['-r', '--random-steps'],
        default=DEFAULT_RANDOM_STEPS,
        minimum=MINIMUM_RANDOM_STEPS,
        maximum=MAXIMUM_RANDOM_STEPS,
    ),
    'RANDOM_TRIALS': _IntCLIArgument(
        description='number of stability randomization trials',
        flags=['-t', '--random-trials'],
        default=DEFAULT_RANDOM_TRIALS,
        minimum=MINIMUM_RANDOM_TRIALS,
        maximum=MAXIMUM_RANDOM_TRIALS,
    ),
    'STABILITY_PERCENTAGE': _IntCLIArgument(
        description='unchanged rankings trials percentage considered stable',
        flags=['-s', '--stability-percent'],
        default=DEFAULT_STABILITY_PERCENTAGE,
        minimum=0,
        maximum=100,
    ),
    'DETAILS': _BoolCLIArgument(
        description='include extra details in report',
        flags=['-d', '--details'],
    ),
    'QUANDARY_PATHS': _StringsCLIArgument(
        description='configuration file path(s)',
    ),
}


class _CLIParser:

    def __init__(self, cli_arguments: dict[str, _BaseCLIArgument]):
        self.errors: list[str] = []
        self.cli_arguments = cli_arguments
        self.parser = argparse.ArgumentParser(description=DESCRIPTION)

    def build(self):
        for dest, cli_argument in self.cli_arguments.items():
            help_parts: list[str] = [cli_argument.description]
            if cli_argument.default is not None:
                help_parts.append(f'(default: {cli_argument.default})')
            kwargs = {
                'dest': dest,
                'default': cli_argument.default,
                'help': cli_argument.help_string,
            }
            if cli_argument.action is not None:
                kwargs['action'] = cli_argument.action
            if cli_argument.nargs is not None:
                kwargs['nargs'] = cli_argument.nargs
            self.parser.add_argument(*cli_argument.flags, **kwargs)

    def parse(self) -> bool:
        parsed_args = self.parser.parse_args()
        failed = False
        for dest, cli_argument in self.cli_arguments.items():
            value_in = getattr(parsed_args, dest)
            try:
                cli_argument.parse(value_in)
            except (ValueError, TypeError) as exc:
                critical_error(f'{dest}: {exc}')
                failed = True
        return not failed


def main():
    """Main function parses the command line and produces report(s)."""
    parser = _CLIParser(_CLI_ARGS)
    parser.build()
    if not parser.parse():
        raise SystemExit(1)
    for config_path in _CLI_ARGS['QUANDARY_PATHS'].value:
        quandary = parse_configuration_file(config_path)
        results = resolve_quandary(quandary)
        stability = analyze_stability(
            quandary,
            results,
            random_steps=_CLI_ARGS['RANDOM_STEPS'].value,
            random_trials=_CLI_ARGS['RANDOM_TRIALS'].value,
            stability_percentage=_CLI_ARGS['STABILITY_PERCENTAGE'].value,
        )
        produce_report(
            quandary,
            results,
            decimal_places=_CLI_ARGS['DECIMAL_PLACES'].value,
            confidence=stability,
            details=_CLI_ARGS['DETAILS'].value,
        )


# This module can be run directly.
if __name__ == '__main__':
    main()
