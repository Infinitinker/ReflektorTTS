<!-- shared-start: the text up to shared-end is the same in every project; change it only where all projects change together. -->

# Development

How to set up ReflektorTTS from source, run it, and run the checks and tests that every pull request must pass. [architecture.md](architecture.md) explains how the code is organized.

<!-- shared-end -->
<!-- shared-start [release]: the text up to shared-end is the same in every project; change it only where all projects change together. -->

How a release is built and published is in [releasing.md](releasing.md).

<!-- shared-end -->

ReflektorTTS is released for Windows. Linux is the second platform, planned: it has no release yet, but its checks and tests run in CI, so the code stays portable until the Linux ports land.

## Requirements (Windows)

- [Python](https://www.python.org/downloads/) 3.13, with the `py` launcher and Tk (both come with python.org's installer).
- [Git](https://git-scm.com/).
- For the native code (the overlay and the sidebar): [MSYS2](https://www.msys2.org/), with the packages `tools/msys2-packages.txt` lists: its 32-bit and 64-bit MinGW toolchains, CMake and Ninja, and clang-format and clang-tidy for the C++ checks; [native/README.md](../native/README.md#on-windows-with-msys2) says how to install them.
- For building a release: Inno Setup 7 (see [releasing.md](releasing.md)).

## Setting up from source

The commands below are for PowerShell or the Command Prompt, run from the repository root:

```powershell
py -3.13 -m venv .venv
```
```powershell
.venv\Scripts\pip install -e .[dev] -c tools\constraints.txt
```

This installs ReflektorTTS with everything it needs, and the `dev` extra adds the tools for tests and checks.

Then build the native code, both builds, as [native/README.md](../native/README.md#building) describes. The 32-bit build, from the **MSYS2 MINGW32** shell in the repository root:

```bash
cmake -S native --preset release-x86 && cmake --build native/build
```

The 64-bit build, with the sidebar, from the **MSYS2 MINGW64** shell:

```bash
cmake -S native --preset release && cmake --build native/build64
```

The presets are in `native/CMakePresets.json`: `release` builds into `native/build64`, `release-x86` into `native/build`, `debug` a 64-bit build with debug information into `build/native-debug`, and `ci` is what the C++ checks configure. Each also writes `compile_commands.json` for editors and clang-tidy.

## Running from source

The desktop app, as users run it: double-click `start.bat` in the repository root, or run

```powershell
.venv\Scripts\reflektortts-desktop --overlay native\build\bin --overlay native\build64\bin
```

Run from source, ReflektorTTS is **ReflektorTTS Dev**, apart from an installed ReflektorTTS: it keeps its settings, profiles, downloads and logs in `%LOCALAPPDATA%\ReflektorTTS Dev` (on Linux, the XDG folders named `ReflektorTTS Dev`, such as `~/.config/ReflektorTTS Dev`), so it starts with fresh settings and no downloads, and leaves the installed one's files alone. The installer does not take it for the installed ReflektorTTS, and it never adds itself to start with Windows. The `REFLEKTORTTS_MODE` environment variable picks the identity of a run from source (`identity.py`): `dev`, the default, which `start.bat` sets, or `e2e`, which the end-to-end test sets; a release is always the installed ReflektorTTS, whatever the variable says. Each has a port of its own for the local API (47821 for the installed ReflektorTTS, 47822 for Dev and 47823 for E2E), so a run from source, the end-to-end test and an installed ReflektorTTS run side by side, each overlay and sidebar connected to the core that started it. A second run of the same one says it is already running and quits.

Logs are written to `%LOCALAPPDATA%\ReflektorTTS Dev\logs` (on Linux `~/.local/state/ReflektorTTS Dev/log`), which the Settings tab's **Open logs folder** button opens. To see the log while working on the code, run ReflektorTTS without the window, in a console, and stop it with Ctrl+C:

```powershell
.venv\Scripts\python -m reflektortts --overlay native\build\bin --overlay native\build64\bin
```

Both take these options (`--help` lists them; a release's `reflektortts.exe`, which has no console of its own, prints it to the terminal it was started from):

- `--overlay FOLDER`: folder with an overlay build. Repeat it to give both a 32-bit and a 64-bit build; the one matching the app is used. Without it, apps run without the overlay. A release finds its overlay builds next to `reflektortts.exe` by itself. The desktop app also finds the sidebar (`reflektortts-sidebar.exe`, which the 64-bit build makes) in the first of these folders that has it; a release has it in the `sidebar` folder next to `reflektortts.exe`.
- `--profiles FOLDER`: folder with custom profiles, used next to the bundled ones. Default: `profiles` in the user data folder (`%LOCALAPPDATA%\ReflektorTTS Dev\profiles` from source, `%LOCALAPPDATA%\ReflektorTTS\profiles` in a release).
- `--hidden`, the desktop app only: starts with only the icon next to the clock, as when Windows starts it at sign-in.

The ReflektorTTS browser, a proof of concept that, for now, reads the captions of YouTube's videos, is opened from the desktop app run from source (**Open ReflektorTTS browser** in the Status tab or the tray menu, which starts `.venv\Scripts\reflektortts-browser --endpoint FILE`, telling it where to write the port and token the core reads its captions with). Started by hand, it needs that argument too, or it only says how to start it; its log, `browser.log`, says which caption tracks the player downloaded. It runs as a process of that name (on Windows the launcher stays the parent of the Python it starts, and of the web view's processes), which is how ReflektorTTS recognizes it, as it does any app, by its executable. On Linux, which cuts a process's name to 15 bytes (`reflektortts-br`), ReflektorTTS takes the full name from the command line.

The sidebar (`reflektortts-sidebar.exe`) and the injector (`reflektortts-inject.exe`) take options of their own, which only ReflektorTTS passes them; [native/README.md](../native/README.md) describes them.

## Checks

The `Checks` workflow (`.github/workflows/checks.yml`) runs every check below for each push to `main` and `dev` and for each pull request; a newer push cancels the run still going. Its jobs:

- `Lint`: Ruff and the import contracts, once, on Linux.
- `Windows Python checks` and `Linux Python checks`: types and tests, on each system.
- `Licenses`: the licenses of everything a release ships, on Windows.
- `C++ checks`: the include directions, clang-format and clang-tidy, on Windows.

Before a commit, run the checks for what you changed and, of the tests, only those of what the change touches, such as `.venv\Scripts\python -m pytest tests\stages\test_tracker.py`: CI runs the full set for every push. When some fail, fix them all first, then repeat only those.

Two checks run in CI only when the `Build Windows app` workflow builds the app, for a pull request or a release, and not for a push. Run them once by hand before pushing a change they cover: `.venv\Scripts\python tools\notices.py --check`, in the release environment, after adding or upgrading a dependency, and both release builds of the C++ code ([native/README.md](../native/README.md#on-windows-with-msys2)) after a change in `native/`.

The `Advisories` workflow (`.github/workflows/advisories.yml`) checks the pinned Python packages against the published security advisories, in one job, `Python advisories`, on Windows. It fails on an advisory of a package a release ships, and only lists those of the other packages CI installs ([Security advisories](#security-advisories)). It runs every Monday, for each push to `main` and `dev` and each pull request that changes the pins, `pyproject.toml` or the workflow, on request (Actions > Advisories > Run workflow), and in every release, which is not drafted while it fails.

Once a month Dependabot opens a pull request to `dev` with new versions of the actions the workflows and the shared actions in `.github/actions/` use (`.github/dependabot.yml`).

### Lint

Ruff's lint rules and formatting, configured in `pyproject.toml`. Ruff checks with every rule except those `pyproject.toml` turns off, each with its reason there; a `# noqa` in the code names its rule and says why:

```powershell
.venv\Scripts\python -m ruff check
```
```powershell
.venv\Scripts\python -m ruff format --check
```

`ruff format` without `--check` formats the files, and `ruff check --fix` applies the safe fixes.

The directions imports run in, as [architecture.md](architecture.md) describes them: the desktop app follows the core only through the local API, plugins are found through their entry points and never import each other, platform code stays in its platform modules, and so on. They are the contracts in `[tool.importlinter]` in `pyproject.toml`, each named after its rule, and [import-linter](https://import-linter.readthedocs.io/) checks them:

```powershell
.venv\Scripts\lint-imports
```

It reads the imports from the source text, so it gives the same result on every system. An import a contract must allow goes into the contract's `ignore_imports`, with a comment saying why.

### Types and tests

```powershell
.venv\Scripts\python -m pytest
```
```powershell
.venv\Scripts\python -m mypy
```

mypy checks the code as it runs on your system. To check it as it runs on the other one too, add `--platform linux` on Windows, or `--platform win32` on Linux:

```powershell
.venv\Scripts\python -m mypy --platform linux
```

Tests live in `tests/`, mirroring `src/reflektortts/` (the tests for `src/reflektortts/stages/tracker.py` are in `tests/stages/test_tracker.py`), together with their fakes, and run without a game, a GPU or the network. The tests of the developer tools are in `tests/tools/`. On Linux, the tests that open a window need a display: CI runs them with `xvfb-run -a` (see [Linux checks on Windows (WSL)](#linux-checks-on-windows-wsl)).

### The VLC profile's test media

`tests/media/vlc/` holds a 24-second video, `test-video.mp4` (320 × 180, H.264 and AAC), and one subtitle file next to it for each format the VLC source knows, each with lines and markup of its own. `cases.json` there lists the ways the files sit next to the video, as VLC finds them, and whether their lines are read:

| Case | Subtitle file | Expected |
| --- | --- | --- |
| `srt` | `test-video.srt` | Read aloud |
| `srt-en-tag` | `test-video.en.srt`, named with the input language | Read aloud |
| `srt-subs-folder` | `subs\test-video.srt`, in VLC's `subs` folder | Read aloud |
| `vtt`, `ass`, `sbv` | `test-video.vtt`, `.ass` or `.sbv` | Read aloud |
| `sub`, `stl` | `test-video.sub` (MicroDVD) or `.stl` (Spruce) | Not read: the Status tab says so, as in "test-video.sub is in a format that cannot be read: convert it to test-video.srt." |

`tests/profiles/test_vlc_media_player_media.py` checks every case in the usual test run: it lays the case out, a fake VLC plays the video at several moments, and the VLC source and the bundled VLC profile's stages must give the lines it expects, in English, or the message the Status tab shows. The media are ReflektorTTS's own work, made for these tests, under its license, GPL-3.0-or-later.

To check the cases in a real VLC as well, lay them out into a folder of your own, one subfolder per case (the folder must be new or empty, and is not part of the repository):

```powershell
.venv\Scripts\python tools\vlc_media.py cases $env:TEMP\vlc-cases
```

Then, with the VLC integration enabled and English as the input language, open each subfolder's `test-video.mp4` in VLC and compare with the table.

The video is made by `tools/vlc_media.py` with FFmpeg, from generated sources only: a test pattern with a frame counter, which needs no font, and a tone. FFmpeg is needed only to make it again, never to run the tests. The committed video was made with FFmpeg 9.0.2 from MSYS2's UCRT64 environment (`mingw-w64-ucrt-x86_64-ffmpeg`, with x264 0.165), which makes the same bytes on every run; another FFmpeg or x264 version may encode it a little differently, which the tests don't mind. To make it again, from the repository root:

```powershell
.venv\Scripts\python tools\vlc_media.py video --ffmpeg C:\msys64\ucrt64\bin\ffmpeg.exe
```

### Licenses

Every license of what a release ships (Python, the Python packages, PyInstaller's parts, the data in `languages.json`, the native programs' libraries and Microsoft's Visual C++ runtime) must be on the allow list in `tools/licenses.py`, or be named for that one component in its `EXCEPTIONS`, with the reason it may ship. The check reads the installed packages, so run it in the environment releases are built from, the `release` extra with the exact versions a release ships:

```powershell
.venv\Scripts\pip install -e .[release] -c tools\constraints.txt
```
```powershell
.venv\Scripts\python tools\licenses.py
```

It lists every component with its license and fails, naming them, when a license is not allowed or an exception is no longer needed. It runs on Windows because a release ships Windows-only packages.

### Security advisories

[pip-audit](https://pypi.org/project/pip-audit/) compares the Python packages with the published security advisories, in two steps, since an advisory matters most in a package that reaches users:

- What a release ships: ReflektorTTS's own dependencies and the `release` extra, as PyInstaller puts code of its own into the built app. Any advisory fails the check, unless `advisories.yml` allows it by name, with the reason.
- Every pin in `tools/constraints.txt`, those used only for the work on the code among them, such as pytest and mypy. Their advisories are only listed.

"Publishing a release" in [releasing.md](releasing.md#publishing-a-release) says what to do about each. To run both by hand, on Windows, install pip-audit, and what a release ships into a new folder outside the checkout (this needs pip 26.2 or newer):

```powershell
.venv\Scripts\pip install pip-audit -c tools\constraints.txt
```
```powershell
.venv\Scripts\pip install --only-deps --target $env:TEMP\reflektortts-shipped ".[release]" -c tools\constraints.txt
```

Then check the folder, adding each `--ignore-vuln` that `advisories.yml` has in the same command, and list the advisories of every pin:

```powershell
.venv\Scripts\pip-audit --path $env:TEMP\reflektortts-shipped
```
```powershell
.venv\Scripts\pip-audit --no-deps --disable-pip -r tools\constraints.txt
```

### C++ checks

The C++ code in `native/` is checked from the repository root. First, that each part includes headers only in the directions [native/README.md](../native/README.md) writes down (`shared/` nothing from `overlay/` or `sidebar/`, and each folder of `overlay/src/` only from the folders listed above it). It needs only Python:

```powershell
.venv\Scripts\python tools\check_includes.py
```

A new folder in `native/overlay/src/` goes into `OVERLAY_FOLDERS` in `tools/check_includes.py`, at its place in the order, and into native/README.md.

The formatting, with clang-format (configured in `.clang-format`), and the static analysis, with clang-tidy (configured in `.clang-tidy`, where each check turned off says why), run in the **MSYS2 MINGW64** shell. They come with the pinned packages ([native/README.md](../native/README.md#on-windows-with-msys2) says how to install them). In the repository root:

```bash
git ls-files 'native/*.cpp' 'native/*.h' | xargs clang-format --dry-run --Werror
```

The same with `-i` in place of `--dry-run --Werror` formats the files. clang-tidy checks both builds' code, since each compiles some that the other does not (an `#else` of `_WIN64`), and reports the compiler's warnings too, those `native/CMakeLists.txt` turns on, as Clang sees them. For the 64-bit build, it reads the compile commands of the `ci` preset, which clang-tidy needs only configured:

```bash
cmake -S native --preset ci
```
```bash
git ls-files 'native/*.cpp' | xargs -P 4 -n 1 clang-tidy -p build/native-ci --quiet
```

For the 32-bit build, it reads those of the `release-x86` preset, configured in the **MSYS2 MINGW32** shell as for [building it](../native/README.md#on-windows-with-msys2) (`cmake -S native --preset release-x86`), and runs in MINGW64, whose clang-tidy is told the 32-bit target; it reads MINGW32's headers. The sidebar and the tests are left out, as the 32-bit build does not make them:

```bash
git ls-files 'native/*.cpp' ':!native/sidebar/*' ':!native/tests/*' | xargs -P 4 -n 1 clang-tidy -p native/build --quiet --extra-arg=--target=i686-w64-mingw32
```

Any finding fails it. Clang and GCC warn about different things, so the `ci` preset also makes GCC's warnings errors when it is built, as CI does; the other presets only show them:

```bash
cmake --build build/native-ci
```

The `ci` and `debug` presets also build the C++ tests in `native/tests/`, written with Catch2, which ctest runs:

```bash
ctest --test-dir build/native-ci --output-on-failure
```

A test is a `TEST_CASE` in the file for the part it tests (`native/tests/sidebar/test_arguments.cpp`), and a new file goes into `native/tests/CMakeLists.txt` with the source files it tests.

### Generated files

The icon of ReflektorTTS is drawn in code by `tools/draw_icon.py`, into `src/reflektortts/icon.ico` and the README's `docs/images/icon.png`. It has two drawings: a detailed one, and a small one for the sizes up to 32 px, with the microphone alone. The script scales each to the round light behind it, by the rule in its docstring, so a changed drawing needs no measuring. After changing one, run the script from the repository root:

```powershell
.venv\Scripts\python tools\draw_icon.py
```

The languages ReflektorTTS knows, with their names, codes and code pages, are in `src/reflektortts/languages.json`, generated by `tools/languages.py` from Unicode CLDR (through Babel, in the `dev` extra) and the other sources its docstring lists. After upgrading Babel, run it from the repository root and review the diff:

```powershell
.venv\Scripts\python tools\languages.py
```

What a language has besides, such as a voice preview sentence (`SAMPLES` in `src/reflektortts/languages.py`) or rules for spelling out numbers (`stages/normalize/languages/`), is added by hand.

`THIRD-PARTY-NOTICES.md` is generated too, by `tools/notices.py`; [releasing.md](releasing.md#dependencies-and-notices) says when.

## Pinned versions

What CI installs comes at versions committed files fix, so a new release of a tool or a package reaches CI, and a release built on GitHub, only through a commit of the project's own. Each file below says how it is refreshed, and how to check a development machine against it.

**`tools/constraints.txt`** pins every Python package CI installs, on Windows and on Linux: what a release ships, the `dev` and `release` extras and pip-audit, with everything they depend on. Every install takes it, with `-c tools\constraints.txt`.

- Refresh: make a venv afresh and install `.[dev,release]` and `pip-audit` into it without `-c`. Test the app, run every check, and put what `pip freeze --exclude-editable` prints below the file's header. Then add the lines only Linux installs, such as `python-xlib`: in WSL ([Linux checks on Windows](#linux-checks-on-windows-wsl)), in a fresh venv, install the wxPython wheel, then `.[dev]` and `pip-audit`, each with `-c` and the new file, and add each line of its `pip freeze --exclude-editable` that the file lacks, except wxPython's own, which names the wheel's URL. Then follow "Dependencies and notices" in [releasing.md](releasing.md#dependencies-and-notices): the notices, `tools/sources.py`, and the release's Python patch release in `.github/workflows/build-windows.yml`.
- Check: `.venv\Scripts\pip install -e .[dev,release] -c tools\constraints.txt --dry-run` would install nothing but ReflektorTTS itself. Without `--dry-run`, it brings the venv to the pins.

**`tools/msys2-packages.txt`** pins MSYS2's MINGW64 and MINGW32 packages, those [native/README.md](../native/README.md#on-windows-with-msys2) installs: its roots, GCC, CMake and Ninja for both builds and Clang's tools in MINGW64, and everything they depend on, all from one date of MSYS2's package databases. CI installs exactly these files (`.github/actions/msys2`).

- Refresh: bring MSYS2 up to date (`pacman -Syu`, again if pacman updated itself), then run `.venv\Scripts\python tools\msys2_packages.py write`, which reads MSYS2's package databases. Install the list's files, rebuild both builds, and run every C++ check. A new root joins with `write --add <full name>`.
- Check: `.venv\Scripts\python tools\msys2_packages.py check`. It compares only the listed packages, so other packages on the machine don't count.
- MSYS2 keeps old files for a long time, but with no promise, so a list left far longer than a release cycle can stop installing. The refresh fixes it.

**The build backend**, hatchling, is pinned in `pyproject.toml`'s `[build-system]`. It is refreshed with the other pins, to hatchling's newest release (`pip index versions hatchling` lists them).

**The other pinned downloads** are named where they are: the release's Python (`python-version` in `.github/workflows/build-windows.yml`), the wxPython wheel (`.github/actions/wxpython`) and Inno Setup's installer with its SHA-256 (`INNO_SETUP_URL` and `INNO_SETUP_SHA256` in `.github/workflows/build-windows.yml`). Each moves by hand, with the files that name it.

**Every refresh** is one `build:` commit, before each release, and whenever a pinned version can no longer be installed. It holds the new versions and only the changes they need, such as fixes for a linter's new findings.

**Before the release, check the security notices of what the pins hold.** The Python packages are pip-audit's, in the `Advisories` workflow, whose log also lists the advisories that don't fail it. No advisory database covers the MSYS2 packages and the libraries `native/CMakeLists.txt` fetches, so check by hand MSYS2's notices, their upstreams' (GCC, binutils, MinGW-w64, CMake, Clang) and those libraries' (Dear ImGui, nlohmann/json, MinHook, SDL, Catch2).

## End-to-end tests

One smoke test, in `tests/e2e/`, runs the desktop app from source as a user does, and follows it through the local API as any client could. The app starts and lists the bundled profiles and the languages; it enables the VLC integration and finds a fake VLC (`tests/e2e/fake_vlc.py`, a small web server that answers as VLC's web interface does, run as a program named `vlc.exe` or `vlc`); it reads the subtitle of the video that VLC plays through the VLC profile's stages and notices VLC closing; it then starts a fake ReflektorTTS browser (`tests/e2e/fake_browser.py`, which serves one video's captions as the browser does, run as a program named `reflektortts-browser.exe` or `reflektortts-browser`), reads a sentence its two caption lines make as one line, notices the browser closing, and logs no errors. The usual test run leaves it out, so run it on its own:

```powershell
.venv\Scripts\python -m pytest -m e2e
```

- **Close ReflektorTTS and VLC first.** The test stops at once if either runs: the app's port is fixed, and a running VLC would be read instead of the fake one.
- **Your own files are never touched.** The app runs as ReflektorTTS E2E, and it and VLC get per-user folders of their own, inside the output folder, so your settings, profiles, downloads and VLC's settings stay as they are. The window opens for a few seconds, and if Windows has a voice for English, it reads the test line aloud.
- **The output** goes to the folder in `E2E_OUTPUT`, or else `build\e2e`. The folder is deleted with everything in it before each run, so give `E2E_OUTPUT` a folder of its own. It holds `report.json` (the steps that passed and how long each took, the one that failed and why, and what the test saw), what the app and the fakes printed (`reflektortts-console.log`, `fake-vlc.log`, `fake-browser.log`), the per-user folders of the run in `home`, with the app's logs, and, on a CI runner only, a screenshot of the screen (`screen.png`).

The `E2E tests` workflow (`.github/workflows/e2e.yml`) runs the test for every push to `main` and `dev` and for every pull request, in two jobs, `Windows E2E tests` and `Linux E2E tests` (Xvfb, with stalonetray as the tray), and on request (Actions > E2E tests > Run workflow, on any branch). Each keeps the output folder as an artifact, with the report in the job summary. You need not run the test before every commit; run it after changes to how the app starts, finds apps, or reads VLC or the browser.

<!-- shared-start: the text up to shared-end is the same in every project; change it only where all projects change together. -->

## Branches

`main` is the stable version and the default branch; day-to-day work happens on `dev`. Work on a branch from `dev` and open the pull request to `dev`; changes reach `main` only through a pull request from `dev`, merged with a merge commit, so `main` keeps the history of `dev`.

The Checks and the E2E tests run for every push to `main` and `dev`, merging a pull request too, and for every pull request; the release builds run for every pull request, for each release and on request.

<!-- shared-end -->

`main` is protected by a branch ruleset (Settings > Rules > Rulesets, "Default branch protection"): it can be changed only through pull requests, and it cannot be deleted or force-pushed. A pull request can be merged once these checks pass, each from the GitHub Actions app: `Lint`, `Windows Python checks`, `Linux Python checks`, `Licenses` and `C++ checks` (all the jobs of the `Checks` workflow), and `Windows build (x64)` (the `Build Windows app` workflow, which builds pull requests but not pushes). The ruleset names the jobs, so renaming one means changing it there too.

## Linux checks on Windows (WSL)

On Windows, the Linux jobs can run in WSL 2 with Ubuntu 26.04, the release the Linux runners use, in a clone of its own inside WSL: a `.venv` made on Windows doesn't run on Linux, and files on the Windows drives are slow to reach from WSL.

Run them before pushing a change that touches Linux: platform code (anything that checks `sys.platform`, such as `desktop/system/tray_host.py` or `desktop/system/folders.py`), paths and the per-user folders, packaging and dependencies, or the Linux CI jobs. Other changes can leave the Linux jobs to CI, which runs them for every push.

In the Ubuntu shell, install the system packages the Linux jobs install: PortAudio, which plays sound, Xvfb, which gives the window's tests a display, stalonetray, a tray for the end-to-end test, and the libraries wxPython loads (GTK 3, WebKitGTK and a few more, as the wxPython action, `.github/actions/wxpython`, lists them):

```bash
sudo apt-get update && sudo apt-get install -y libportaudio2 xvfb stalonetray libgtk-3-0t64 libwebkit2gtk-4.1-0 libnotify4 libsdl2-2.0-0 libsm6 libxtst6 libxxf86vm1 libcurl4t64 libtiff6 libpcre2-32-0 libwebpdemux2
```

To try the ReflektorTTS browser on videos, also install GStreamer's codecs, which WebKitGTK plays video with. The Linux jobs leave them out, since their tests play no video; without them, YouTube says the browser cannot play its videos:

```bash
sudo apt-get install -y gstreamer1.0-libav gstreamer1.0-plugins-bad
```

Ubuntu 26.04's own Python is newer than the 3.13 ReflektorTTS uses, so install 3.13 from the [deadsnakes PPA](https://launchpad.net/~deadsnakes/+archive/ubuntu/ppa), with venv and Tk, next to the system's Python:

```bash
sudo add-apt-repository -y ppa:deadsnakes/ppa && sudo apt-get install -y python3.13 python3.13-venv python3.13-tk
```

Clone your Windows checkout into `~/Projekty`, so commits you haven't pushed are checked too, and set it up. If your checkout is somewhere other than `D:\Projekty\ReflektorTTS`, use its path (`D:\` is `/mnt/d/`), and replace `dev` with the branch you work on:

```bash
git clone --branch dev /mnt/d/Projekty/ReflektorTTS ~/Projekty/ReflektorTTS
```
PyPI has no wxPython for Linux but its source, which takes long to build, so install the wheel wxPython builds for Ubuntu 26.04 first, as the Linux jobs do:

```bash
cd ~/Projekty/ReflektorTTS && python3.13 -m venv .venv && .venv/bin/pip install https://github.com/wxWidgets/Phoenix/releases/download/wxPython-4.3.2/wxpython-4.3.2+ubuntu2604-cp313-cp313-linux_x86_64.whl -c tools/constraints.txt
```
```bash
cd ~/Projekty/ReflektorTTS && .venv/bin/pip install -e ".[dev]" -c tools/constraints.txt
```

The clone is only for running the checks: make and commit changes in the Windows checkout, and `git pull` in the clone brings them in (`git fetch`, then `git checkout <branch>`, another branch). Build and test in the clone, never in the checkout on `/mnt/d`.

Then, in `~/Projekty/ReflektorTTS`, with the environment active (`. .venv/bin/activate`), run what each Linux job runs.

**Lint** (`checks.yml`):

```bash
python -m ruff check && python -m ruff format --check && lint-imports
```

**Linux Python checks** (`checks.yml`):

```bash
python -m mypy && xvfb-run -a python -m pytest
```

**Linux E2E tests** (`e2e.yml`), with a tray on the screen first:

```bash
xvfb-run -a -s "-screen 0 1920x1080x24" sh -c 'stalonetray & python -m tests.e2e.wait_for_tray && python -m pytest -m e2e'
```

**Windows release files** (`build-windows.yml`) and the Release workflow's **Check the version** and **Draft the release** run on Linux too, but only check a build's files, the tag and the version, and draft the release on GitHub: they have nothing to run locally.
