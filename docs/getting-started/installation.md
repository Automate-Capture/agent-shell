# Installation

The repository is `agent-shell`; the Python package is `collab`. It is not published on PyPI: install it from source.

```bash
git clone https://github.com/Automate-Capture/agent-shell.git
cd agent-shell
pip install -e ".[dev]"
```

## Requirements

- Python 3.10 or later.
- No runtime dependencies (the library uses only the standard library). The `dev` extra adds pytest, pytest-cov and ruff; the `docs` extra adds MkDocs Material.

## Check the install

```bash
python -c "import collab; print(collab.SessionManager, collab.CapabilityRegistry)"
pytest
```
