"""
Shared command-line resolution of the resource root and of the configuration file.

Hodegos resolves both, as its specification states
(https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md). The root of a
command is the option ``--root``, else the environment variable ``CHROMATA_ROOT``, else the nearest
folder, from the current one upwards, that holds ``chromata.yml`` at one of its places, else the
current folder. The places of a folder are, in order, the file ``chromata.yml`` in the folder, in
its subfolder ``.config/`` and in its subfolder ``config/``; two places holding the file are an
error. A configuration file kept in another folder, such as ``settings/``, is named by the
option ``--config`` of ``chromata-build``. The configuration file, ``chromata.yml``, is the build
manifest that ``chromata-build`` reads; its paths are relative to the root.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from hodegos import DiscoveryError, Tool, discover

from chromata.manifest import ManifestError

#: Convention of Chromata for Hodegos: the file ``chromata.yml`` and the variable ``CHROMATA_ROOT``.
TOOL = Tool("chromata", ("yml",))


def add_root_argument(parser: argparse.ArgumentParser) -> None:
    """Add the optional ``-r``, ``--root`` option shared by every command."""
    parser.add_argument(
        "-r",
        "--root",
        type=Path,
        help="resource root against which palette references and the paths of chromata.yml "
             f"resolve (default: {TOOL.variable}, else the nearest folder, from the current one "
             "upwards, holding chromata.yml, .config/chromata.yml or config/chromata.yml, else "
             "the current folder)",
    )


def discover_configuration(
    root: Path | None = None, config: Path | None = None
) -> tuple[Path, Path | None]:
    """
    Return the root of a command and its configuration file, located through Hodegos.

    Parameters
    ----------
    root : Path or None
        The value of ``--root``, relative to the current folder; None to take the root from
        ``CHROMATA_ROOT`` or to search for it.
    config : Path or None
        The value of ``--config``, relative to the current folder.

    Returns
    -------
    tuple[Path, Path or None]
        The root, resolved, and the configuration file: ``config`` when named, otherwise the single
        place of the root holding ``chromata.yml``, or None when no place holds it.

    Raises
    ------
    ManifestError
        If ``config`` names no file, or if two places of the root hold ``chromata.yml``.
    """
    try:
        found = discover(TOOL, root=root, config=config)
    except DiscoveryError as error:
        raise ManifestError(str(error)) from error
    path = found.configuration.path if found.configuration is not None else None
    return found.root.resolve(), path
