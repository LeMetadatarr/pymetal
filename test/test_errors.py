"""A failed or unrecognised reply raises, and is never returned as data."""
import itertools
from pathlib import Path

import pytest
import requests

from pymetal import MetalArchives, UnexpectedPageError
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


@pytest.mark.parametrize("text", ["", " \n"])
def test_an_empty_lyrics_reply_is_no_lyrics(text):
    assert lyrics.get_lyrics_by_song_id(1, _client(200, text)) is None


def _random_client(*replies):
    """A client whose site gives *replies*, then the last one for ever."""
    queue = list(replies)
    ids = itertools.count(14)

    def get(self, url, **kwargs):
        status, text = queue.pop(0) if len(queue) > 1 else queue[0]
        reply = _Reply(status, text)
        # each roll is another band, so no reply comes from the cache
        reply.url = f"https://www.metal-archives.com/bands/X/{next(ids)}" if url.endswith("random") else url
        return reply

    client = Client(cache_ttl=0)
    client.session = type("S", (), {"get": get})()
    return client


BAND = (200, (Path(__file__).parent / "fixtures" / "html" / "band_carcass.html").read_text())


@pytest.mark.parametrize("status", [200, 429, 503])
def test_random_band_rolls_again_after_an_error_page(status):
    client = _random_client((200, ""), (status, ERROR_PAGE), BAND)
    assert MetalArchives(client=client).random_band(sleep_between=0).name == "Carcass"


@pytest.mark.parametrize("status,error", [(200, UnexpectedPageError), (503, requests.HTTPError)])
def test_random_band_raises_the_last_error(status, error):
    client = _random_client((200, ""), (status, ERROR_PAGE))
    with pytest.raises(error):
        MetalArchives(client=client).random_band(max_attempts=3, sleep_between=0)


@pytest.mark.parametrize("reply", [
    {"error": "x"},
    {"error": "x", "iTotalRecords": 0, "aaData": []},
    {"iTotalRecords": 5},
    {"aaData": []},
    {"iTotalRecords": 5, "aaData": []},
])
def test_the_harvester_raises_on_an_error_reply(reply):
    from pymetal.harvest.bands import MetalArchivesSource

    source = MetalArchivesSource()
    source.get_json = lambda url, params=None: reply
    with pytest.raises(UnexpectedPageError):
        source.fetch(0)


def test_the_harvester_ends_on_an_empty_list():
    from pymetal.harvest.bands import MetalArchivesSource

    source = MetalArchivesSource()
    source.get_json = lambda url, params=None: {"error": "", "iTotalRecords": 0, "aaData": []}
    assert source.fetch(0) == ([], None)


def test_random_band_rolls_again_after_an_empty_band_page():
    client = _random_client((200, ""), (200, ""), (200, ""), BAND)
    assert MetalArchives(client=client).random_band(sleep_between=0).name == "Carcass"


def test_random_band_rolls_again_after_a_bot_challenge():
    client = _random_client((200, ""), BAND)
    answer = client.session.get
    challenges = [RuntimeError("bot challenge served")]

    def get(url, **kwargs):
        if challenges:
            raise challenges.pop()
        return answer(url, **kwargs)

    client.session.get = get
    assert MetalArchives(client=client).random_band(sleep_between=0).name == "Carcass"
