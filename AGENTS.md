# AGENTS.md

pymetal reads Metal Archives into pydantic models. See docs/developer_guide.md for the layout.

Setup and tests:

```bash
uv venv
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest test/ --ignore=test/license_tests.py
```

Rules:

- A page without the asked data raises `UnexpectedPageError`.
- Tests use saved or made-up pages.
- Never edit `pymetal/version.py`.
