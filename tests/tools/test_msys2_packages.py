"""The MSYS2 package list: reading pacman's databases, comparing versions as pacman does, following
dependencies and what packages provide, writing the list and checking an install against it, on a
fake MSYS2 folder whose sync databases are plain tar files."""

import datetime as dt
import io
import os
import tarfile
from pathlib import Path

import msys2_packages
import pytest
from msys2_packages import Listed, Package, PackageError

X64 = "mingw-w64-x86_64-"
X86 = "mingw-w64-i686-"
DATABASE_DAY = dt.datetime(2026, 11, 12, 10, 0, tzinfo=dt.UTC)


def desc(package: Package) -> str:
    lines = [f"%NAME%\n{package.name}\n", f"%VERSION%\n{package.version}\n", "%ARCH%\nany\n"]
    for field, values in (("DEPENDS", package.depends), ("PROVIDES", package.provides)):
        if values:
            lines.append(f"%{field}%\n" + "".join(f"{value}\n" for value in values))
    return "\n".join(lines)


def plain(path: Path) -> bytes:
    """The fake MSYS2's databases are tar files already."""
    return path.read_bytes()


def sync(root: Path, mingw64: list[Package], mingw32: list[Package] = [], *, day: dt.datetime = DATABASE_DAY) -> Path:  # noqa: B006 - never changed
    """Writes the MINGW64 and MINGW32 sync databases under root, as tar files with a desc per package."""
    folder = root / "var" / "lib" / "pacman" / "sync"
    folder.mkdir(parents=True, exist_ok=True)
    for name, packages in (("mingw64", mingw64), ("mingw32", mingw32)):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as archive:
            for package in packages:
                data = desc(package).encode("utf-8")
                member = tarfile.TarInfo(f"{package.name}-{package.version}/desc")
                member.size = len(data)
                archive.addfile(member, io.BytesIO(data))
        database = folder / f"{name}.db"
        database.write_bytes(buffer.getvalue())
        os.utime(database, (day.timestamp(), day.timestamp()))
    return root


def install(root: Path, packages: list[Package]) -> Path:
    """Writes pacman's local database for the packages under root."""
    for package in packages:
        folder = root / "var" / "lib" / "pacman" / "local" / f"{package.name}-{package.version}"
        folder.mkdir(parents=True)
        (folder / "desc").write_text(desc(package), encoding="utf-8")
    return root


def test_the_sync_databases_of_both_environments_are_read(tmp_path: Path) -> None:
    root = sync(
        tmp_path,
        [Package(f"{X64}gcc", "16.2.0-6", depends=(f"{X64}libgcc",), provides=(f"{X64}cc",))],
        [Package(f"{X86}gcc", "16.2.0-6")],
    )

    assert msys2_packages.synced(root, plain) == {
        f"{X64}gcc": Package(f"{X64}gcc", "16.2.0-6", depends=(f"{X64}libgcc",), provides=(f"{X64}cc",)),
        f"{X86}gcc": Package(f"{X86}gcc", "16.2.0-6"),
    }


def test_the_local_database_is_read(tmp_path: Path) -> None:
    root = install(tmp_path, [Package(f"{X64}zlib", "1.4-2", depends=(f"{X64}crt",)), Package("pacman", "6.1.0-21")])

    assert msys2_packages.installed(root) == {
        f"{X64}zlib": Package(f"{X64}zlib", "1.4-2", depends=(f"{X64}crt",)),
        "pacman": Package("pacman", "6.1.0-21"),
    }


@pytest.mark.parametrize(
    ("left", "right", "order"),
    [
        ("16.2.0-6", "16.2.0-6", 0),
        ("16.2.0-6", "16.2.0-7", -1),
        ("16.10.0-1", "16.2.0-1", 1),
        ("1.0a-1", "1.0-1", -1),
        ("1.0.1-1", "1.0-1", 1),
        ("1.0-1", "1.0.a-1", -1),
        ("14.0.0.r598.ge3d18511f-1", "14.0.0-1", 1),
        ("1~3.0.10-1", "3.0.10-1", 1),
        ("1~3.0.10-1", "2~1.0-1", -1),
        ("16.2.0-6", "16.2.0", 0),
        ("007-1", "7-1", 0),
    ],
)
def test_versions_compare_as_pacman_compares_them(left: str, right: str, order: int) -> None:
    """Epochs, releases, letters against digits and leading zeros order as pacman's vercmp orders them."""
    assert msys2_packages.compare_versions(left, right) == order
    assert msys2_packages.compare_versions(right, left) == -order


def test_the_closure_follows_dependencies_and_what_packages_provide() -> None:
    packages = {
        package.name: package
        for package in (
            Package(f"{X64}gcc", "16.2.0-6", depends=(f"{X64}cc-libs>=16", f"{X64}zlib")),
            Package(f"{X64}gcc-libs", "16.2.0-6", provides=(f"{X64}cc-libs=16.2.0-6",)),
            Package(f"{X64}zlib", "1.4-2"),
            Package(f"{X64}unused", "1.0-1"),
        )
    }

    found = msys2_packages.closure(packages, [f"{X64}gcc"])

    assert [package.name for package in found] == [f"{X64}gcc", f"{X64}gcc-libs", f"{X64}zlib"]


def test_a_dependency_the_databases_lack_is_named() -> None:
    packages = {f"{X64}app": Package(f"{X64}app", "1.0-1", depends=(f"{X64}missing",))}

    with pytest.raises(PackageError, match=f"{X64}missing is not in MSYS2's package databases"):
        msys2_packages.closure(packages, [f"{X64}app"])


def test_a_dependency_too_old_in_the_databases_is_named() -> None:
    packages = {
        f"{X64}app": Package(f"{X64}app", "1.0-1", depends=(f"{X64}zlib>=1.5",)),
        f"{X64}zlib": Package(f"{X64}zlib", "1.4-2"),
    }

    with pytest.raises(PackageError, match=rf"{X64}zlib>=1\.5 is needed, and the databases have {X64}zlib 1\.4-2"):
        msys2_packages.closure(packages, [f"{X64}app"])


def test_write_lists_both_environments_closures_with_their_roots_and_the_database_day(tmp_path: Path) -> None:
    root = sync(
        tmp_path / "msys64",
        [
            Package(f"{X64}gcc", "16.2.0-6", depends=(f"{X64}libgcc=16.2.0-6",)),
            Package(f"{X64}libgcc", "16.2.0-6"),
            Package(f"{X64}ninja", "1.13.2-1"),
        ],
        [Package(f"{X86}gcc", "16.2.0-6")],
    )
    path = tmp_path / "msys2-packages.txt"

    msys2_packages.write(path, root, add=[f"{X64}gcc", f"{X64}ninja", f"{X86}gcc"], decompress=plain)
    text = path.read_text(encoding="utf-8")
    assert "package databases of 2026-11-12:" in text
    assert [line for line in text.splitlines() if not line.startswith("#")] == [
        f"{X86}gcc 16.2.0-6 root",
        f"{X64}gcc 16.2.0-6 root",
        f"{X64}libgcc 16.2.0-6",
        f"{X64}ninja 1.13.2-1 root",
    ]

    msys2_packages.write(path, root, remove=[f"{X64}ninja"], decompress=plain)
    assert msys2_packages.read_list(path) == [
        Listed(f"{X86}gcc", "16.2.0-6", root=True),
        Listed(f"{X64}gcc", "16.2.0-6", root=True),
        Listed(f"{X64}libgcc", "16.2.0-6"),
    ]


def test_write_refuses_a_root_that_is_not_a_mingw_package(tmp_path: Path) -> None:
    root = sync(tmp_path / "msys64", [Package(f"{X64}gcc", "16.2.0-6")])

    with pytest.raises(PackageError, match="gcc is not a MINGW64 or MINGW32 package"):
        msys2_packages.write(tmp_path / "msys2-packages.txt", root, add=["gcc"], decompress=plain)


def test_write_refuses_a_root_that_another_package_provides(tmp_path: Path) -> None:
    root = sync(tmp_path / "msys64", [Package(f"{X64}gcc-libs", "16.2.0-6", provides=(f"{X64}cc-libs=16.2.0-6",))])

    with pytest.raises(PackageError, match=rf"package databases: {X64}cc-libs\."):
        msys2_packages.write(tmp_path / "msys2-packages.txt", root, add=[f"{X64}cc-libs"], decompress=plain)


def test_write_refuses_a_root_with_a_version_constraint(tmp_path: Path) -> None:
    root = sync(tmp_path / "msys64", [Package(f"{X64}gcc", "16.2.0-6")])

    with pytest.raises(PackageError, match=rf"package databases: {X64}gcc>=16\."):
        msys2_packages.write(tmp_path / "msys2-packages.txt", root, add=[f"{X64}gcc>=16"], decompress=plain)


def test_write_refuses_to_remove_what_is_not_a_root(tmp_path: Path) -> None:
    root = sync(tmp_path / "msys64", [Package(f"{X64}gcc", "16.2.0-6")])
    path = tmp_path / "msys2-packages.txt"
    msys2_packages.write(path, root, add=[f"{X64}gcc"], decompress=plain)

    with pytest.raises(PackageError, match=f"Not a root of the list: {X64}zlib"):
        msys2_packages.write(path, root, remove=[f"{X64}zlib"], decompress=plain)


def test_urls_name_each_environments_folder_and_keep_the_epoch() -> None:
    assert msys2_packages.urls([Listed(f"{X64}pkgconf", "1~3.0.10-1"), Listed(f"{X86}gcc", "16.2.0-6")]) == [
        f"https://repo.msys2.org/mingw/mingw64/{X64}pkgconf-1~3.0.10-1-any.pkg.tar.zst",
        f"https://repo.msys2.org/mingw/mingw32/{X86}gcc-16.2.0-6-any.pkg.tar.zst",
    ]


def test_the_check_allows_more_packages_and_the_exact_check_does_not(tmp_path: Path) -> None:
    """A developer may have more MINGW64 and MINGW32 packages than the list; CI may not."""
    packages = msys2_packages.installed(
        install(
            tmp_path,
            [
                Package(f"{X64}gcc", "16.2.0-7"),
                Package(f"{X64}zlib", "1.4-2"),
                Package(f"{X64}gdb", "17.1-1"),
                Package(f"{X86}extra", "1.0-1"),
                Package("pacman", "6.1.0-21"),
                Package("git", "2.52.0-1"),
            ],
        )
    )
    listed = [
        Listed(f"{X64}gcc", "16.2.0-6", root=True),
        Listed(f"{X64}zlib", "1.4-2"),
        Listed(f"{X86}cmake", "4.4.5-1"),
    ]
    expected = [
        f"{X64}gcc 16.2.0-6 is listed and 16.2.0-7 is installed",
        f"{X86}cmake 4.4.5-1 is listed and not installed",
    ]

    assert msys2_packages.differences(listed, packages, exact=False) == expected
    assert msys2_packages.differences(listed, packages, exact=True) == [
        *expected,
        f"{X86}extra 1.0-1 is installed and not listed",
        f"{X64}gdb 17.1-1 is installed and not listed",
    ]


def test_the_exact_check_prints_the_base_without_comparing_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = install(tmp_path / "msys64", [Package(f"{X64}zlib", "1.4-2"), Package("pacman", "6.1.0-21")])
    path = tmp_path / "msys2-packages.txt"
    path.write_text(f"# A comment.\n{X64}zlib 1.4-2 root\n", encoding="utf-8")

    assert msys2_packages.check(path, root, exact=True) == []
    assert capsys.readouterr().out == "MSYS2's base, not compared: pacman 6.1.0-21\n"


def test_a_line_that_is_not_a_package_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "msys2-packages.txt"
    path.write_text(f"{X64}zlib==1.4-2\n", encoding="utf-8")

    with pytest.raises(PackageError, match="expected <name> <version>"):
        msys2_packages.read_list(path)
