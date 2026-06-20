# Getting Started with TReqs

This guide covers installing TReqs-NG from source and setting up a development environment.

## Prerequisites

- **Python 3.10 or higher**
- **Git**
- **pip** (usually included with Python)

## Installing from Source

The [dependency specifier](https://packaging.python.org/en/latest/specifications/dependency-specifiers/#dependency-specifiers) `[dev]` is used only for local TReqs development, as it installs the optional extensions needed by this repo’s requirements, not by the TReqs CLI itself.

### macOS

**1. Install Python (if needed)**

Check your Python version:

```bash
python3 --version
```

If Python 3.10+ is not installed, install it via Homebrew:

```bash
brew install python@3.12
```

**2. Clone and install**

```bash
git clone https://gitlab.com/treqs-on-git/treqs-ng.git
cd treqs-ng
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**3. Verify installation**

```bash
treqs --version
```

### Linux

**1. Install Python (if needed)**

Debian/Ubuntu:

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv git
```

> **Note:** Ubuntu 22.04+ and Debian 12+ include Python 3.10+. On older systems (Ubuntu 20.04, Debian 11), install a newer Python via the [deadsnakes PPA](https://launchpad.net/~deadsnakes/+archive/ubuntu/ppa):
> ```bash
> sudo add-apt-repository ppa:deadsnakes/ppa
> sudo apt install python3.12 python3.12-venv
> ```
> Then use `python3.12` instead of `python3` in the commands below.

**2. Clone and install**

```bash
git clone https://gitlab.com/treqs-on-git/treqs-ng.git
cd treqs-ng
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**3. Verify installation**

```bash
treqs --version
```

### Windows (PowerShell)

**1. Install Python (if needed)**

```powershell
winget install Python.Python.3.12
```

**2. Clone and install**

```powershell
git clone https://gitlab.com/treqs-on-git/treqs-ng.git
cd treqs-ng
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

If you get an execution policy error when activating the venv, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**3. Verify installation**

```powershell
treqs --version
```

## Development Tools

The `[dev]` install includes additional tools:
- **coverage** - Code coverage measurement
- **ruff** - Python linter and formatter
- **treqsext_gitlab** - GitLab extension (required for `treqs check` on this repo)

### Running tests

```bash
python3 -m unittest discover -s tests
```

With coverage:

```bash
coverage run -m unittest discover -s tests
coverage report
```

### Linting

Check for issues:

```bash
ruff check .
```

Auto-fix and format:

```bash
ruff check --fix .
ruff format .
```

## Troubleshooting

### "command not found: treqs"

Make sure your virtual environment is activated:

- macOS/Linux: `source .venv/bin/activate`
- Windows: `.\.venv\Scripts\Activate.ps1`

### lxml installation fails

lxml requires C libraries:

- macOS: `brew install libxml2 libxslt`
- Debian/Ubuntu: `sudo apt install libxml2-dev libxslt-dev`
- Windows: Upgrade pip with `python -m pip install --upgrade pip`

### Install fails with "file:" dependency error

The `[dev]` extras include a relative path dependency. Older pip versions don't handle this correctly. Upgrade pip first:

```bash
python -m pip install --upgrade pip
```

Then retry the install.

### Permission errors

Never use `sudo pip install`. Use a virtual environment or install with `--user`:

```bash
pip install --user -e .
```

## Uninstalling

```bash
pip uninstall treqs-ng
```

To remove the virtual environment, delete the `.venv` directory.
