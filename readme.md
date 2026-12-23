# pymetal
<!-- agent-hint
covers: what the package does, install, one example, links
source: pymetal/archives.py, pymetal/models.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

A Python client for [Encyclopaedia Metallum](https://www.metal-archives.com/) (the Metal Archives). It reads bands, lineups, releases, tracks, artists, labels, reviews and lyrics, and returns them as `pydantic` models. It needs no account or key.

## Install

Python 3.11 or later.

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow "pymetal>=2.0.0a1"
```

The extra `harvest` adds the bulk harvest of all bands. The extra `antibot` installs `unblock_requests`, see [Advanced use](docs/advanced_usage.md#the-connection).

## Use

```py
from pymetal import MetalArchives

ma = MetalArchives()
for hit in ma.search_bands(country="PT", genre="Heavy", year_from=1980, year_to=1989):
    print(hit.ma_id, hit.name)
```

## Without the network

A client of its own can give the pages. This one gives a made-up band page.

```python
from pymetal import MetalArchives

PAGE = b"""<html><body><div id="band_info"><h1><a href="https://www.metal-archives.com/bands/Made_Up/1">Made Up</a></h1></div>
<div id="band_stats"><dl><dt>Country of origin:</dt><dd>Portugal</dd><dt>Genre:</dt><dd>Heavy, Doom</dd></dl></div></body></html>"""


class MadeUp:
    def get(self, path, params=None, use_cache=True):
        class Reply:
            content, text, url = PAGE, PAGE.decode(), path
        return Reply()


band = MetalArchives(client=MadeUp()).get_band(1)
print(band.name, "/", band.country, "/", band.genres)
```

```text
Made Up / Portugal / ['Heavy', 'Doom']
```

## Documentation

| Page | Content |
| :--- | :--- |
| [Index](docs/index.md) | The reading order |
| [Getting started](docs/getting_started.md) | Search, bands, releases, lyrics |
| [Reference](docs/api_reference.md) | Functions, models, client |
| [Advanced use](docs/advanced_usage.md) | Limits of the data, cache, connection, harvest |
| [Developer guide](docs/developer_guide.md) | Layout, tests, fixtures |

[`examples/`](examples/) has a tour of the calls, catalog walks, a lyrics crawl and an HTTP server with FastAPI.

## Terms

You are responsible for the terms of Metal Archives.

## Licence

Apache-2.0.
