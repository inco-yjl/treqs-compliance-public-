## Active developers

- Eric Knauss @oerich (Owner, Maintainer)
- @grischal (Maintainer)
- @rashidahk (Maintainer)
- @piotr20a (Developer)
- @halldor95 (Developer)
- @egillsmari (Developer)
- @andri95 (Developer)
- @latiif (Developer)

## Past contributions

TReqs has been developed over a period of time and many have contributed directly or indirectly.

- [T-Reqs v1](https://github.com/regot-chalmers/treqs)
- [T-Reqs: Key idea and User Stories](https://arxiv.org/abs/1805.02769)

### Thesis work

- [Gebremichael, Mebrahtom Guesh: Master's thesis](https://odr.chalmers.se/handle/20.500.12380/300667), [gitlab](https://gitlab.com/mebrahtom/treqs)
- [Kasauli, Rashidah: PhD thesis](https://research.chalmers.se/en/publication/517099)
- [Alsahhar, Yazan and Bulai, Gabriel-Marian: Bachelor's thesis](https://gupea.ub.gu.se/handle/2077/62550)
- Chen, Yu-Jhen: Project work

# Contributing to TReqs

To ensure the stability and correctness of our codebase, we have a suite of tests that cover various aspects of the
project. Before you submit any changes, it's important to run these tests locally to catch any potential issues.
We use the built-in unittest framework in Python to manage and run our tests. To run the tests locally, follow these
steps:

## Development Setup

### Local Environment

1. Clone the repository:

   ```bash
   git clone https://gitlab.com/treqs-on-git/treqs-ng.git
   cd treqs-ng
   ```

2. Create and activate a virtual environment:

   ```bash
   # Create virtual environment
   python -m venv .venv

   # Activate virtual environment (Linux/macOS)
   source .venv/bin/activate

   # Activate virtual environment (Windows)
   # .venv\Scripts\activate
   ```

3. Install with development dependencies:

   ```bash
   pip install -e .[dev]
   ```

4. Verify the installation:

   ```bash
   # Check Python version
   python --version

   # Check treqs installation
   treqs --version
   ```

Note: Remember to always activate your virtual environment when working on the project:

```bash
source .venv/bin/activate  # Linux/macOS
```

To deactivate the virtual environment when you're done:

```bash
deactivate
```

### Code Style

We use Ruff for code formatting and linting. The configuration is in `pyproject.toml`.

- To check your code:

  ```bash
  ruff check .
  ruff format --check .
  ```

- To auto-fix violations where possible:

  ```bash
  ruff check --fix .
  ```

- To format code:

  ```bash
  ruff format .
  ```

### VS Code Setup

1. Install required extension:
   - [Ruff](https://marketplace.visualstudio.com/items?itemName=charliermarsh.ruff) (ID: `charliermarsh.ruff`) for code formatting and linting.

2. The repository includes VS Code settings in `.vscode/settings.json` for consistent formatting:

   ```json
   {
       "editor.formatOnSave": true,
       "editor.codeActionsOnSave": {
           "source.fixAll.ruff": "explicit"
       },
       "ruff.format.args": ["--line-length=120"],
       "[python]": {
           "editor.defaultFormatter": "charliermarsh.ruff"
       }
   }
   ```

### Running Tests

- __Clone the Repository__: Begin by cloning the repository to your local machine using the following command:

```bash
git clone https://gitlab.com/treqs-on-git/treqs-ng.git
```

- __Navigate to the Project Directory__: Change your current working directory to the project's root
  folder:

```bash
cd treqs-ng
```

- __Run Tests__: Use the following command to run all the tests in the directory and its subdirectories:

```bash
python3 -m unittest discover -s tests
```

If `python` on your system already is set to version 3.*, you can run the tests using:

```bash
python -m unittest discover -s tests
```

- __Coverage report__: Use the following command to create a coverage report and then to show it:

```bash
coverage run -m unittest discover
coverage report -m
```
