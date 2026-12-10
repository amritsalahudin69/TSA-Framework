# TSA 1.7.5 Installation

This guide installs the pure-Python wheel into a user-owned virtual environment.
It does not require administrator/root access. Distribution is
`PRIVATE_INTERNAL_DISTRIBUTION`, limited to the creator and authorized team
members. No private 1.7.5 release is currently published and no private
repository has been verified; do not download from the public
`TSA-Framework` repository.

After the owner grants access to the verified private repository, download
`tsa_engineering_os-1.7.5-py3-none-any.whl` and `SHA256SUMS.txt` from its
private Releases page. Verify the wheel hash against that manifest before
installing. The runtime has no third-party dependencies. Private/internal use
does not require a public open-source license, but secrets, third-party
materials, and unauthorized content must still be checked.

## Windows PowerShell

Requires Python 3.10+ and the Python Launcher (`py`); substitute `python` if
the launcher is unavailable.

```powershell
py -3.10 -m venv "$HOME\.tsa\venv"
& "$HOME\.tsa\venv\Scripts\python.exe" -m pip install .\tsa_engineering_os-1.7.5-py3-none-any.whl
& "$HOME\.tsa\venv\Scripts\tsa.exe" --help
& "$HOME\.tsa\venv\Scripts\tsa.exe" version
```

## Windows Git Bash

Use Windows Python. This is not a Linux environment or install.

```bash
python -m venv "$HOME/.tsa/venv"
source "$HOME/.tsa/venv/Scripts/activate"
python -m pip install ./tsa_engineering_os-1.7.5-py3-none-any.whl
tsa.exe --help
tsa.exe version
```

## Ubuntu WSL

Use Python installed inside Ubuntu, not Windows Python.

```bash
python3 -m venv "$HOME/.tsa/venv"
. "$HOME/.tsa/venv/bin/activate"
python -m pip install /path/to/tsa_engineering_os-1.7.5-py3-none-any.whl
tsa --help
tsa version
```

## Native Linux and macOS

Use the platform's Python 3.10+ and a user-owned virtual environment.

```bash
python3 -m venv "$HOME/.tsa/venv"
. "$HOME/.tsa/venv/bin/activate"
python -m pip install /path/to/tsa_engineering_os-1.7.5-py3-none-any.whl
tsa --help
tsa version
```

For all platforms, activate the environment in each new terminal, or call its
`Scripts`/`bin` executable by full path. Do not add a system-wide PATH entry.
Initialize each project separately with `tsa init`; package installation does
not create or migrate project state. Back up `.tsa/` project data and shared
knowledge independently before upgrades.

**Validation notice:** Windows PowerShell, Git Bash, and Ubuntu WSL have local
smoke-test evidence. Python 3.10 wheel install, CLI, MCP, health, and both test
suites pass in an isolated Ubuntu 24.04 Linux container hosted by the available
WSL2 Docker engine. macOS and the GitHub Actions matrix still require actual
runner results; this document alone is not a platform acceptance result.
