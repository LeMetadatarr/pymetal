# Developer guide
<!-- agent-hint
covers: layout, design rules, new calls, fixtures, tests
source: pymetal/, test/
generated: no
verify: python ../.github/scripts/check_examples.py
see: ../AGENTS.md
-->

| Path | Content |
| :--- | :--- |
| `pymetal/archives.py` | `MetalArchives` |
| `pymetal/http.py` | `Client` and its cache |
| `pymetal/locators.py` | Addresses, selectors, code tables |
| `pymetal/models.py` | Models and enums |
| `pymetal/endpoints/` | One module for each kind of page |
| `pymetal/harvest/` | The bulk harvest |

## Rules

- A function of `pymetal.endpoints` returns models, not the page data.
- `Client` does HTTP and cache, not parsing.
- New addresses and code tables go into `locators.py`.
- A page without the asked data raises `UnexpectedPageError`, not an empty result.

## A new call

1. Add the address and selectors to `locators.py`, and the model to `models.py`.
2. Write the function in `endpoints/`, and export it in `endpoints/__init__.py`.
3. Add the method to `MetalArchives`.
4. Save a page as a fixture and test the parser with it.

## Tests

```bash
uv venv
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest test/ --ignore=test/license_tests.py
```

`test/conftest.py` has a `FakeClient` that gives saved pages from `test/fixtures/html/`. `python test/fixtures/_capture.py` gets the pages again from the site and overwrites them.

---
[← Prev](advanced_usage.md) · [Home](index.md)
