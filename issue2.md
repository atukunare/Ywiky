Add a minimal GitHub Actions workflow so every PR is checked.

**Scope**
- `.github/workflows/ci.yml`, matrix Python 3.9 / 3.11 / 3.12 on ubuntu-latest (macos-latest optional)
- Steps: `python -m py_compile scripts/*.py`, then `python -m unittest discover tests` once tests exist (see the tests issue)
- No third-party actions beyond `actions/checkout` and `actions/setup-python`
