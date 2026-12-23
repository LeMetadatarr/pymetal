# Advanced use
<!-- agent-hint
covers: limits of track and lineup data, cache, connection, harvest
source: pymetal/endpoints/releases.py, pymetal/endpoints/bands.py, pymetal/http.py, pymetal/harvest/bands.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: api_reference.md
-->

## What the track data does not tell

| Field | Limit |
| :--- | :--- |
| `TrackAppearance.band_id` | The band of a release with one band. On a `Split`, the band that the "BAND - Song" title names, or `None` when two bands of the split have that name. Else 0: use `release.band_ids` |
| `TrackAppearance.song_id` | The number of the track on the page. When that is not a number, `release_id * 1000 + track_no` |
| `disc_no`, `is_bonus` | Always 1 and `False` |
| `ReleaseLineup.band_id` | The band of a release with one band, or of the group on a split. `None` for staff, and when the page does not tell which band |
| `get_other_versions()` | `type` is the type of the release that you asked for, which takes one more request. `title` comes from the address of a version, so punctuation that the address drops is lost |

## Lineup dates

`get_lineup()` gives one row for each table row of the band page. `date_from` and `date_to` are the first start and the last end of all periods in the role: for `Bass (1986-1996, 2007-present)` they are 1986 and `None`. `None` is `present` or unknown (`?`), and also a role without a period. A single year is its own end. Only the periods at the start of a bracket count: in `(1995-1997, as in 1349)`, 1349 is not a year. A year with a question mark, such as `1995?`, is unknown.

## Cache

`Client` keeps replies in memory, 512 at most, for 300 seconds. `Client(cache_ttl=0)` keeps them for the life of the client. `client.get(path, use_cache=False)` passes the cache for one request.

## The connection

`Client` uses `curl_cffi` with the TLS fingerprint of a browser. When `unblock_requests` is installed, also through the extra `harvest`, it uses its `CloudflareSession` with the prefix `PYMETAL` and with the Wayback Machine as a fallback, so a reply can be an archived copy.

A session of your own:

```py
from curl_cffi import requests
from pymetal import Client, MetalArchives

client = Client()
client.session = requests.Session(impersonate="chrome120", proxies={"https": "http://localhost:8080"})
ma = MetalArchives(client=client)
```

pymetal does not wait between your calls. Add a pause in a long crawl, as [`examples/portuguese_heavy_metal_pre2000.py`](../examples/portuguese_heavy_metal_pre2000.py) does.

## Harvest all bands

```bash
uv pip install --prerelease=allow "pymetal[harvest]>=2.0.0a1"
pymetal-harvest --output datasets
```

The harvest reads the band list of the site, 500 bands in each request, with 3 seconds between requests. It writes JSONL rows with `ma_id`, `name`, `url`, `country`, `genre` and `status`, as the site sends them; a value can hold HTML. It uses a plain `requests` session, not `Client`. An HTTP error status raises the `requests` error after four tries. A reply without the table raises `UnexpectedPageError`. In both cases, the next run continues from the saved position. The other options are those of [harvestkit](https://github.com/LeMetadatarr/harvestkit/tree/dev/docs).

---
[← Prev](api_reference.md) · [Home](index.md) · [Next →](developer_guide.md)
