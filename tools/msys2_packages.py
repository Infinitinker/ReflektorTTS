r"""Keeps tools/msys2-packages.txt, the exact MSYS2 MINGW64 and MINGW32 packages native/ is built
and checked with in CI.

MSYS2 has no dated snapshots, so the list names each package's exact version, and CI installs those
files from MSYS2's repository. The list holds its roots, marked "root", and every package they depend
on, followed through the packages' dependencies and what each package provides, as pacman resolves
them. write reads them from MSYS2's package databases (var/lib/pacman/sync/mingw64.db and
mingw32.db, as pacman last synced them), so every version is of one date, whatever is installed;
check compares the list with the installed packages (var/lib/pacman/local). Both read files only,
under MSYS2_ROOT (C:\msys64 when it is not set), and never run pacman. The databases are
zstd-compressed tar files, which Python's tarfile can't read, so write decompresses them with
MSYS2's own zstd.

Run it from the repository root:

    python tools/msys2_packages.py write [--add ROOT] [--remove ROOT]
    python tools/msys2_packages.py urls
    python tools/msys2_packages.py check [--exact]

write recomputes the list from the package databases, with roots added or removed by their full
names, and fails on a root that is not a package's own name in the databases, a dependency they
lack or a version that does not meet a dependency's constraint. urls prints the repository's URL
of each package file. check prints every listed package that is not installed at its version, and
exits with 1 if there is one; with --exact, CI's check, the installed MINGW64 and MINGW32 packages
must also be exactly the listed ones.
"""

import argparse
import datetime as dt
import io
import os
import re
import subprocess
import sys
import tarfile
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Environment:
    """One of MSYS2's environments: its package database and the start of its packages' names."""

    name: str
    prefix: str

    @property
    def repository(self) -> str:
        return f"https://repo.msys2.org/mingw/{self.name}"


ENVIRONMENTS = (Environment("mingw64", "mingw-w64-x86_64-"), Environment("mingw32", "mingw-w64-i686-"))
DATED = ENVIRONMENTS[0]
"""The environment whose database gives the list its date."""
LIST = Path(__file__).with_name("msys2-packages.txt")
DEFAULT_ROOT = Path("C:/msys64")
ROOT_MARK = "root"
BASE = ("bash", "msys2-runtime", "pacman")
"""MSYS2's own packages that check --exact prints for the record, without comparing them."""
HEADER = """\
# The MSYS2 MINGW64 and MINGW32 packages native/ is built and checked with in CI, from MSYS2's
# package databases of {date}: the roots, marked "root", and every package they depend on, one per
# line as pacman -Q prints it. CI installs exactly these files from MSYS2's repository and fails on
# any other version, and on any other MINGW64 or MINGW32 package.
#
# Refreshed on purpose, before each release, in a build: commit of its own, as "Pinned versions" in
# docs/development.md says:
#     python tools/msys2_packages.py write [--add <full name of a new root>]
"""
DEPENDENCY = re.compile(r"^(?P<name>[^<>=]+)(?:(?P<operator><=|>=|<|>|=)(?P<version>.+))?$")

Decompress = Callable[[Path], bytes]
"""Gives a package database's tar, from its compressed file."""


class PackageError(Exception):
    """A list that can't be written or read, with what to do about it."""


@dataclass(frozen=True)
class Package:
    """A package, as a pacman database describes it."""

    name: str
    version: str
    depends: tuple[str, ...] = ()
    provides: tuple[str, ...] = ()


@dataclass(frozen=True)
class Listed:
    name: str
    version: str
    root: bool = False


def fields(text: str) -> dict[str, list[str]]:
    """The fields of a pacman database file: each %NAME% line and the lines under it up to a blank one."""
    found: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in text.splitlines():
        if len(line) > 1 and line.startswith("%") and line.endswith("%"):
            current = found.setdefault(line.strip("%"), [])
        elif not line:
            current = None
        elif current is not None:
            current.append(line)
    return found


def package(desc: str) -> Package:
    """The package a desc file describes."""
    values = fields(desc)
    return Package(
        name=values["NAME"][0],
        version=values["VERSION"][0],
        depends=tuple(values.get("DEPENDS", ())),
        provides=tuple(values.get("PROVIDES", ())),
    )


def _pacman_folder(msys2_root: Path, folder: str) -> Path:
    return msys2_root / "var" / "lib" / "pacman" / folder


def installed(msys2_root: Path) -> dict[str, Package]:
    """Every installed package, by name, read from pacman's local database."""
    database = _pacman_folder(msys2_root, "local")
    if not database.is_dir():
        message = f"MSYS2's package database is not in {database}: set MSYS2_ROOT to the folder MSYS2 is in."
        raise PackageError(message)
    packages = [package(desc.read_text(encoding="utf-8")) for desc in sorted(database.glob("*/desc"))]
    return {found.name: found for found in packages}


def zstd(msys2_root: Path) -> Decompress:
    """Decompresses with MSYS2's own zstd, under msys2_root."""
    program = msys2_root / "usr" / "bin" / "zstd.exe"

    def decompress(path: Path) -> bytes:
        if not program.is_file():
            message = f"MSYS2's zstd is not in {program}: set MSYS2_ROOT to the folder MSYS2 is in."
            raise PackageError(message)
        result = subprocess.run([str(program), "-dc", str(path)], capture_output=True, check=False)
        if result.returncode:
            message = f"zstd could not read {path}: {result.stderr.decode(errors='replace').strip()}"
            raise PackageError(message)
        return result.stdout

    return decompress


def _database(msys2_root: Path, environment: Environment) -> Path:
    database = _pacman_folder(msys2_root, "sync") / f"{environment.name}.db"
    if not database.is_file():
        message = f"MSYS2's {environment.name} package database is not in {database}: run pacman -Sy in MSYS2 first."
        raise PackageError(message)
    return database


def synced(msys2_root: Path, decompress: Decompress) -> dict[str, Package]:
    """Every package of the MINGW64 and MINGW32 databases, by name, as pacman last synced them."""
    packages: dict[str, Package] = {}
    for environment in ENVIRONMENTS:
        with tarfile.open(fileobj=io.BytesIO(decompress(_database(msys2_root, environment)))) as archive:
            for member in archive.getmembers():
                if member.isfile() and member.name.endswith("/desc"):
                    content = archive.extractfile(member)
                    if content is not None:
                        found = package(content.read().decode("utf-8"))
                        packages[found.name] = found
    return packages


def _skip(text: str, start: int, wanted: Callable[[str], bool]) -> int:
    """The index of the first character from start on that is not wanted."""
    while start < len(text) and wanted(text[start]):
        start += 1
    return start


def _compare_part(left: str, right: str) -> int:  # noqa: C901, PLR0911 - pacman's rpmvercmp, step by step
    """Compares two parts of a version as pacman's rpmvercmp does: -1, 0 or 1.

    Runs of digits and of letters are compared in turn, numbers as numbers; a run of digits is newer
    than one of letters.
    """
    if left == right:
        return 0
    one = two = 0
    while one < len(left) and two < len(right):
        start_one, start_two = one, two
        one = _skip(left, one, lambda character: not character.isalnum())
        two = _skip(right, two, lambda character: not character.isalnum())
        if one == len(left) or two == len(right):
            break
        if one - start_one != two - start_two:
            return -1 if one - start_one < two - start_two else 1
        start_one, start_two = one, two
        numeric = left[one].isdigit()
        kind: Callable[[str], bool] = str.isdigit if numeric else str.isalpha
        one, two = _skip(left, one, kind), _skip(right, two, kind)
        first, second = left[start_one:one], right[start_two:two]
        if not second:
            return 1 if numeric else -1
        if numeric:
            first, second = first.lstrip("0"), second.lstrip("0")
            if len(first) != len(second):
                return 1 if len(first) > len(second) else -1
        if first != second:
            return 1 if first > second else -1
    rest_left, rest_right = left[one:], right[two:]
    if not rest_left and not rest_right:
        return 0
    # A version with more left is newer, unless what it has more of starts with a letter: 1.0a is older than 1.0.
    if (not rest_left and not rest_right[0].isalpha()) or (rest_left and rest_left[0].isalpha()):
        return -1
    return 1


def _split_version(version: str) -> tuple[str, str, str | None]:
    """A version's epoch, version and release: 1~3.0.10-1 is ("1", "3.0.10", "1").

    MSYS2 writes the epoch with ~ where pacman elsewhere writes :; a version without one has the epoch 0.
    """
    epoch, separator, rest = version.partition("~")
    if not separator or not epoch.isdigit():
        epoch, rest = "0", version
    upstream, dash, release = rest.rpartition("-")
    if not dash:
        return epoch, rest, None
    return epoch, upstream, release


def compare_versions(left: str, right: str) -> int:
    """Compares two package versions, [epoch~]version[-release], as pacman does: -1, 0 or 1.

    The releases are compared only when both versions have one, so 16.2.0-6 meets =16.2.0.
    """
    left_epoch, left_version, left_release = _split_version(left)
    right_epoch, right_version, right_release = _split_version(right)
    order = _compare_part(left_epoch, right_epoch) or _compare_part(left_version, right_version)
    if order or left_release is None or right_release is None:
        return order
    return _compare_part(left_release, right_release)


def satisfies(version: str, operator: str, wanted: str) -> bool:
    """Whether a version meets a dependency's constraint, such as >= 1.2."""
    order = compare_versions(version, wanted)
    return {"=": order == 0, "<": order < 0, "<=": order <= 0, ">": order > 0, ">=": order >= 0}[operator]


def provider(packages: dict[str, Package], dependency: str) -> Package:
    """The package that meets a dependency: the package of that name, or one that provides it."""
    match = DEPENDENCY.match(dependency)
    if not match:
        message = f"{dependency!r} is not a dependency pacman's database writes."
        raise PackageError(message)
    name, operator, wanted = match["name"], match["operator"], match["version"]
    candidates: list[tuple[Package, str | None]] = []
    if name in packages:
        candidates.append((packages[name], packages[name].version))
    for candidate in packages.values():
        for provided in candidate.provides:
            provided_name, _, provided_version = provided.partition("=")
            if provided_name == name:
                candidates.append((candidate, provided_version or None))
    if not candidates:
        message = f"{name} is not in MSYS2's package databases. Update MSYS2 (pacman -Syu), then run this again."
        raise PackageError(message)
    for candidate, version in candidates:
        if operator is None or (version is not None and satisfies(version, operator, wanted)):
            return candidate
    versions = ", ".join(f"{candidate.name} {candidate.version}" for candidate, _ in candidates)
    message = f"{dependency} is needed, and the databases have {versions}. Update MSYS2, then run this again."
    raise PackageError(message)


def closure(packages: dict[str, Package], roots: Iterable[str]) -> list[Package]:
    """The roots and every package they depend on, sorted by name."""
    found: dict[str, Package] = {}
    waiting = [provider(packages, root) for root in roots]
    while waiting:
        next_package = waiting.pop()
        if next_package.name in found:
            continue
        found[next_package.name] = next_package
        waiting += [provider(packages, dependency) for dependency in next_package.depends]
    return sorted(found.values(), key=lambda found_package: found_package.name)


def environment_of(name: str) -> Environment:
    """The environment a package belongs to, by the start of its name."""
    for environment in ENVIRONMENTS:
        if name.startswith(environment.prefix):
            return environment
    prefixes = " or ".join(environment.prefix for environment in ENVIRONMENTS)
    message = f"{name} is not a MINGW64 or MINGW32 package: their names start with {prefixes}."
    raise PackageError(message)


def read_list(path: Path) -> list[Listed]:
    """The packages of the list, without its comments."""
    listed = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) not in {2, 3} or parts[2:] not in ([], [ROOT_MARK]):
            message = f"{path}:{number}: expected <name> <version>, then {ROOT_MARK} for a root: {line}"
            raise PackageError(message)
        listed.append(Listed(parts[0], parts[1], root=len(parts) == len(("name", "version", ROOT_MARK))))
    return listed


def database_date(msys2_root: Path) -> str:
    """The day, in UTC, of the MINGW64 package database pacman last synced, as YYYY-MM-DD."""
    modified = dt.datetime.fromtimestamp(_database(msys2_root, DATED).stat().st_mtime, tz=dt.UTC)
    return modified.date().isoformat()


def list_text(packages: Sequence[Package], roots: Iterable[str], date: str) -> str:
    """The list's file: its header, then each package, the roots marked."""
    root_names = set(roots)
    lines = [
        f"{listed.name} {listed.version}" + (f" {ROOT_MARK}" if listed.name in root_names else "")
        for listed in packages
    ]
    return HEADER.format(date=date) + "\n".join(lines) + "\n"


def write(
    path: Path,
    msys2_root: Path,
    add: Sequence[str] = (),
    remove: Sequence[str] = (),
    decompress: Decompress | None = None,
) -> list[Package]:
    """Writes the list again from the package databases, with roots added or removed."""
    roots = {item.name for item in read_list(path) if item.root} if path.exists() else set()
    missing = sorted(root for root in remove if root not in roots)
    if missing:
        message = f"Not a root of the list: {', '.join(missing)}."
        raise PackageError(message)
    for root in add:
        environment_of(root)
    roots = (roots | set(add)) - set(remove)
    if not roots:
        message = "The list has no roots: name one with --add."
        raise PackageError(message)
    databases = synced(msys2_root, decompress or zstd(msys2_root))
    unknown = sorted(root for root in add if root not in databases)
    if unknown:
        message = (
            f"Not the name of a package in MSYS2's package databases: {', '.join(unknown)}. "
            "Name a root by its package's own full name, without a version."
        )
        raise PackageError(message)
    packages = closure(databases, sorted(roots))
    path.write_text(list_text(packages, roots, database_date(msys2_root)), encoding="utf-8", newline="\n")
    return packages


def file_name(item: Listed) -> str:
    return f"{item.name}-{item.version}-any.pkg.tar.zst"


def urls(listed: Iterable[Listed]) -> list[str]:
    return [f"{environment_of(item.name).repository}/{file_name(item)}" for item in listed]


def differences(listed: Sequence[Listed], packages: dict[str, Package], *, exact: bool) -> list[str]:
    """Every listed package that is not installed at its version.

    With exact, also every installed MINGW64 or MINGW32 package that is not listed.
    """
    found = []
    for item in listed:
        present = packages.get(item.name)
        if present is None:
            found.append(f"{item.name} {item.version} is listed and not installed")
        elif present.version != item.version:
            found.append(f"{item.name} {item.version} is listed and {present.version} is installed")
    if exact:
        names = {item.name for item in listed}
        prefixes = tuple(environment.prefix for environment in ENVIRONMENTS)
        found += [
            f"{name} {packages[name].version} is installed and not listed"
            for name in sorted(packages)
            if name.startswith(prefixes) and name not in names
        ]
    return found


def check(path: Path, msys2_root: Path, *, exact: bool) -> list[str]:
    """The differences between the list and the installed packages, printed with the base's versions."""
    packages = installed(msys2_root)
    if exact:
        base = ", ".join(f"{name} {packages[name].version}" for name in BASE if name in packages)
        print(f"MSYS2's base, not compared: {base}")
    return differences(read_list(path), packages, exact=exact)


def msys2_root() -> Path:
    """Where MSYS2 is: MSYS2_ROOT, else C:/msys64."""
    root = os.environ.get("MSYS2_ROOT")
    return Path(root) if root else DEFAULT_ROOT


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Keeps tools/msys2-packages.txt, MSYS2's pinned MINGW64 and MINGW32 packages."
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    write_parser = subcommands.add_parser("write", help="recompute the list from MSYS2's package databases")
    write_parser.add_argument("--add", action="append", default=[], metavar="ROOT", help="add a root, by its full name")
    write_parser.add_argument(
        "--remove", action="append", default=[], metavar="ROOT", help="remove a root, by its full name"
    )
    subcommands.add_parser("urls", help="print the URL of each listed package's file")
    check_parser = subcommands.add_parser("check", help="compare the installed packages with the list")
    check_parser.add_argument("--exact", action="store_true", help="also fail on installed packages not listed")
    options = parser.parse_args(arguments)
    try:
        if options.command == "write":
            packages = write(LIST, msys2_root(), options.add, options.remove)
            print(
                f"Wrote {len(packages)} packages to {LIST.name}, from the databases of {database_date(msys2_root())}."
            )
        elif options.command == "urls":
            print("\n".join(urls(read_list(LIST))))
        else:
            found = check(LIST, msys2_root(), exact=options.exact)
            if found:
                print("\n".join(found))
                print(f"\n{len(found)} differences from {LIST.name}.")
                sys.exit(1)
            print(f"The installed packages match {LIST.name}.")
    except PackageError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
