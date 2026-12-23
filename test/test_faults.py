"""Faults in filters, ids, dates and versions. Saved pages only."""
import logging

import pytest

from pymetal import MetalArchives
from pymetal.endpoints.bands import _parse_role_dates, get_lineup
from pymetal.endpoints.releases import get_other_versions, get_release, get_release_lineup
from pymetal.endpoints.search import search_albums, search_bands, search_songs
from pymetal.models import CreditSection, ReleaseType


def _sent(fake_client, fixture="search_bands_carcass.json"):
    """A client that keeps the params of each search."""
    client = fake_client({"search": fixture})
    client.sent = []
    real = client.get_json

    def get_json(path, params=None):
        client.sent.append(dict(params or {}))
        return real(path, params)

    client.get_json = get_json
    return client


@pytest.mark.parametrize("status", ["active", "ACTIVE", ["Active"]])
def test_a_status_as_text_filters(fake_client, status):
    client = _sent(fake_client)
    list(search_bands("x", status=status, client=client))
    assert client.sent[0]["status[]"] == [1]


@pytest.mark.parametrize("search", [search_albums, search_songs])
@pytest.mark.parametrize("release_type", ["demo", ReleaseType.DEMO, [ReleaseType.DEMO]])
def test_one_release_type_filters(fake_client, search, release_type):
    fixture = "search_albums_carcass.json" if search is search_albums else "search_songs_heartwork.json"
    one, listed = _sent(fake_client, fixture), _sent(fake_client, fixture)
    list(search("x", release_type=release_type, client=one))
    list(search("x", release_type=["Demo"], client=listed))
    assert one.sent[0]["releaseType[]"] == listed.sent[0]["releaseType[]"]


def test_an_unknown_name_is_a_warning_and_the_rest_stays(fake_client, caplog):
    client = _sent(fake_client)
    with caplog.at_level(logging.WARNING):
        list(search_bands("x", status=["active", "actve"], client=client))
    assert client.sent[0]["status[]"] == [1] and "actve" in caplog.text


def test_get_lyrics_uses_the_client_of_the_call(fake_client):
    class Refuses:
        def get(self, *args, **kwargs):
            raise AssertionError("the client of the facade was used")

        get_json = get

    client = fake_client({"search": "search_songs_heartwork.json", "lyrics": "lyrics_172090.html"})
    assert next(MetalArchives(client=Refuses()).get_lyrics("Heartwork", client=client))


def test_tracks_and_credits_of_one_band_hold_its_id(fake_client):
    client = fake_client({"albums/_/_/451600": "release_heartwork.html"})
    release, _, appearances = get_release(451600, client=client)
    assert release.band_ids == [14] and {a.band_id for a in appearances} == {14}
    rows = get_release_lineup(451600, client=client)
    assert {r.band_id for r in rows if r.section is CreditSection.BAND} == {14}
    assert {r.band_id for r in rows if r.section is CreditSection.STAFF} == {None}


def _split(fake_client, old, new):
    """The saved split page, with other text."""
    client = fake_client({"albums/_/_/1": "release_split.html"})
    real = client.get

    def get(path, **kwargs):
        resp = real(path, **kwargs)
        assert old.encode() in resp.content
        resp.content = resp.content.replace(old.encode(), new.encode())
        return resp

    client.get = get
    rows = get_release_lineup(1, client=client)
    return {r.artist_name: r.band_id for r in rows if r.section is CreditSection.BAND}


def test_a_track_of_two_bands_of_one_name_has_no_id(fake_client):
    client = fake_client({"albums/_/_/1": "release_split.html"})
    real = client.get

    def get(path, **kwargs):
        resp = real(path, **kwargs)
        resp.content = resp.content.replace(b"S.O.B", b"Napalm Death")
        return resp

    client.get = get
    _, _, appearances = get_release(1, client=client)
    assert appearances and {a.band_id for a in appearances} == {None}


def test_two_bands_of_one_name_give_no_id(fake_client):
    of = _split(fake_client, "S.O.B<", "Napalm Death<")
    assert of["Shane Embury"] is None and of["Yasue"] is None


def test_a_group_with_an_unknown_name_has_no_band(fake_client):
    of = _split(fake_client, "<strong>S.O.B</strong>", "<strong>S.O.B (Japan)</strong>")
    assert of["Shane Embury"] == 219 and of["Yasue"] is None


def test_credits_of_a_split_hold_the_band_of_their_group(fake_client):
    client = fake_client({"albums/_/_/1": "release_split.html"})
    rows = get_release_lineup(1, client=client)
    of = {r.artist_name: r.band_id for r in rows if r.section is CreditSection.BAND}
    assert of["Shane Embury"] == 219 and of["Yasue"] == 6214
    assert {r.band_id for r in rows if r.section is CreditSection.STAFF} == {None}


@pytest.mark.parametrize("role, dates", [
    ("Vocals (1985-1990, 2007-present)", ("1985", None)),
    ("Guitars (1984-1985, 1987-1989)", ("1984", "1989")),
    ("Bass (1986, 1991, 1992-1994, 1997-1998)", ("1986", "1998")),
    ("Guitars (1984-1993), Vocals (1984-1986)", ("1984", "1993")),
    ("Drums, Vocals (additional) (1984-1985)", ("1984", "1985")),
    ("Bass (1985)", ("1985", "1985")),
    ("Bass (1999-2001 live)", ("1999", "2001")),
    ("Bass (1995?)", (None, None)),
    ("Bass (1995?-1997)", (None, "1997")),
    ("Bass (1995-1997?)", ("1995", None)),
    ("Bass (1984-1985 1990 tour)", ("1984", "1985")),
    ("Bass (1995 1349 cover)", ("1995", "1995")),
    ("Bass (1999-2001, live?)", ("1999", "2001")),
    ("Bass (1995-1997, as in 1349)", ("1995", "1997")),
    ("Bass (1991-1993 / 1999; 2003 live)", ("1991", "2003")),
    ("Drums (?-1995)", (None, "1995")),
    ("Drums (1995-?)", ("1995", None)),
    ("Drums", (None, None)),
])
def test_role_dates_cover_every_period(role, dates):
    assert _parse_role_dates(role) == dates


def test_the_lineup_of_a_saved_page_reads_every_period(fake_client):
    rows = get_lineup(14, client=fake_client({"bands/_/14": "band_carcass.html"}))
    ends = {r.date_to for r in rows if r.role == "Bass, Vocals (1986-1996, 2007-present)"}
    assert ends == {None}


def test_versions_have_a_title_and_the_type_of_the_release(fake_client):
    client = fake_client({"release/ajax-versions": "release_versions_heartwork.html",
                          "albums/_/_/451600": "release_ep_heartwork.html"})
    versions = get_other_versions(451600, client=client)
    assert {v.title for v in versions} >= {"Heartwork"}
    assert not any(v.title[:4].isdigit() or " 1993" in v.title for v in versions)
    assert {v.type for v in versions} == {ReleaseType.EP}
    assert versions[0].release_date == "October 18th, 1993"


class _Random:
    def __init__(self, inner):
        self.inner = inner

    def get(self, path, params=None, use_cache=True):
        resp = self.inner.get("bands/_/67")
        if "random" in path:
            resp.url = "https://www.metal-archives.com/bands/Mayhem/67"
        return resp


def test_a_random_band_of_another_genre_is_a_warning(fake_client, caplog):
    client = _Random(fake_client({"bands/_/67": "band_mayhem.html"}))
    with caplog.at_level(logging.WARNING):
        band = MetalArchives(client=client).random_band("death", max_attempts=2, sleep_between=0)
    assert band.ma_id == 67 and "death" in caplog.text
