"""A failed or unrecognised reply raises, and is never returned as data."""
import pytest
import requests

from pymetal import UnexpectedPageError
from pymetal.endpoints import artists, bands, browse, labels, lyrics, releases, search
from pymetal.http import Client

ERROR_PAGE = "<!DOCTYPE html><html><body><h1>Error 404</h1></body></html>"


class _Reply:
    url = ""

    def __init__(self, status, text):
        self.status_code, self.text, self.content = status, text, text.encode()

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


def _client(status, text):
    client = Client(cache_ttl=0)
    client.session = type("S", (), {"get": lambda self, url, **kw: _Reply(status, text)})()
    return client


CALLS = {
    "band": lambda c: bands.get_band(1, c),
    "lineup": lambda c: bands.get_lineup(1, c),
    "links": lambda c: bands.get_links(1, client=c),
    "recommendations": lambda c: bands.get_band_recommendations(1, c),
    "artist": lambda c: artists.get_artist(1, c),
    "label": lambda c: labels.get_label(1, c),
    "release": lambda c: releases.get_release(1, c),
    "release_lineup": lambda c: releases.get_release_lineup(1, c),
    "versions": lambda c: releases.get_other_versions(1, c),
    "discography": lambda c: releases.get_discography(1, c),
    "lyrics": lambda c: lyrics.get_lyrics_by_song_id(1, c),
    "countries": lambda c: browse.list_countries(c),
    "search": lambda c: list(search.search_bands("x", client=c)),
    "browse": lambda c: list(browse.browse_bands_by_letter("A", client=c)),
    "band_reviews": lambda c: list(browse.get_band_reviews(1, client=c)),
}


@pytest.mark.parametrize("call", CALLS.values(), ids=CALLS)
@pytest.mark.parametrize("status", [403, 404, 429, 500])
def test_an_error_status_raises(call, status):
    with pytest.raises(requests.HTTPError):
        call(_client(status, '{"error": "x"}'))


@pytest.mark.parametrize("call", CALLS.values(), ids=CALLS)
def test_a_page_without_the_data_raises(call):
    with pytest.raises(UnexpectedPageError):
        call(_client(200, ERROR_PAGE))


@pytest.mark.parametrize("name", ["search", "browse", "band_reviews"])
@pytest.mark.parametrize("reply", ['{"error": "x"}', '{"error": "x", "aaData": []}'])
def test_a_json_error_raises(name, reply):
    with pytest.raises(UnexpectedPageError):
        CALLS[name](_client(200, reply))
