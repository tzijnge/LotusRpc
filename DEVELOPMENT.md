# Development guide

This page describes how to set up a development environment for LotusRPC, run the checks that CI runs, and submit a change.
For using LotusRPC see the [documentation](https://tzijnge.github.io/LotusRpc/). For making a release see [releasing.md](releasing.md).

## Prerequisites

- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) to manage Python and the virtual environment. A global Python installation is not needed
- Git
- For the C++ tests: CMake, Ninja and a C++11 (or newer) compiler

## Python environment

```sh
git clone https://github.com/tzijnge/LotusRpc.git
cd LotusRpc
uv sync --all-extras
```

It picks a Python that satisfies `requires-python` in `pyproject.toml`: a Python that is already managed by `uv` first, otherwise one found on the system, and it downloads one if there is none. It then creates a virtual environment in `.venv`.
It installs LotusRPC in editable mode, so changes to `src/lrpc` take effect immediately, together with the pinned runtime dependencies, the optional extras (`--all-extras`, needed for type checking of the serial transport) and the `dev` dependency group (`pytest`, `mypy`, `ruff`, `pylint`, `towncrier`, ...).
Versions are locked in `uv.lock`.

Run tools with `uv run`, which does not require the environment to be activated:

```sh
uv run pytest
uv run lrpcg --help
```

Python 3.10 is the oldest supported version. To test with another version use `uv run --python 3.10 pytest`.

### Visual Studio Code

Select the interpreter in `.venv` (`Python: Select Interpreter`). The extensions for `ruff`, `mypy` and `pylint` should use the tools installed in that environment, so that they match the versions used in CI. In `settings.json`:

```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/Scripts/python.exe",
    "ruff.importStrategy": "fromEnvironment",
    "mypy-type-checker.importStrategy": "fromEnvironment",
    "pylint.importStrategy": "fromEnvironment"
}
```

On Linux and macOS the interpreter is `.venv/bin/python`.

## Checks

CI runs the following checks on every pull request. Run them locally before pushing:

| Check | Command |
| --- | --- |
| Python unit tests | `uv run pytest` |
| Lint | `uv run ruff check` |
| Type check | `uv run mypy` |
| Lint | `uv run pylint src` |
| YAML lint | `uv run yamllint $(git ls-files '*.yml' '*.yaml')` |
| C++ formatting | `clang-format` (see `.clang-format`) |
| Spelling in documentation | `npx cspell` (needs Node.js) |

Tool configuration is in [pyproject.toml](pyproject.toml). Python files are formatted with `uv run ruff format`. Words that are correct but unknown to the spell checker are added to `words` in `cspell.json`. Inline code and code blocks are not spell checked.

## C++ unit tests

The C++ tests generate code from the definitions in `tests/testdata` with `lrpcg`, so they need the Python environment above. CMake calls `uv run lrpcg`, which means `uv` must be on the `PATH`. `googletest` and `etl` are downloaded by CMake.

```sh
cmake -B cmake_build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_STANDARD=17
cmake --build cmake_build --parallel
ctest --test-dir cmake_build --output-on-failure
```

Generated code is rebuilt when the generator sources, schema, meta definition or C++ resources in `src/lrpc` change.
Address sanitizer and undefined behavior sanitizer are enabled by default. Turn them off with `-DENABLE_ASAN=OFF` and `-DENABLE_UBSAN=OFF`.
Use `-DENABLE_CLANG_TIDY=ON` to run `clang-tidy` during the build.

## Changing dependencies

Runtime dependencies are listed in `[project]` in `pyproject.toml`, development tools in `[dependency-groups]`. Pin exact versions in both places. After editing:

```sh
uv lock
uv sync --all-extras
```

Commit `uv.lock` together with `pyproject.toml`. CI uses `uv sync --locked`, which fails if the lock file is out of date. Dependency updates are proposed automatically every month (see `.github/dependabot.yml`).

## Submitting a change

1. Create a branch. Branches are conventionally named after the issue, for example `#216-start-using-uv`
2. Make the change and add tests
3. Add a news fragment to [changes](changes), named `<issue number>.<type>.md`, where type is `feature`, `bugfix`, `doc`, `removal` or `misc`. The text is the release note. Preview the result with `uv run towncrier build --draft`
4. Open a pull request. CI checks that a news fragment is present
