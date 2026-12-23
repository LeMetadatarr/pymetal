# Getting started
<!-- agent-hint
covers: facade, search, band, lineup, release, credits, lyrics
source: pymetal/archives.py, pymetal/endpoints/
generated: no
verify: python ../.github/scripts/check_examples.py
see: api_reference.md
-->

`MetalArchives` has a method for each call and holds one `Client`. The same calls are functions of `pymetal.endpoints`. Each of these functions that sends a request takes `client=`.

```py
from pymetal import MetalArchives, ReleaseType, CreditSection
ma = MetalArchives()
```

## Search

```py
for band in ma.search_bands(country="PT", status=["active"], year_from=1980, year_to=1989):
    print(band.ma_id, band.name)

for release in ma.search_albums(band_name="Carcass", release_type=[ReleaseType.EP], paginate=True):
    print(release.ma_id, release.title)

for song in ma.search_songs(lyrics="ace of spades"):
    print(song.band_name, "-", song.title, song.lyrics_id)
```

A search gives at most `page_size` (200) results. With `paginate=True` it reads all pages.

## Band and lineup

```py
band = ma.get_band(14)
print(band.country, band.formed_in, band.genres, band.current_label_name)

for member in ma.get_lineup(14):
    print(member.status, member.artist_name, member.role)
```

## Release

```py
release, songs, appearances = ma.get_release(451600)
print(release.title, release.type, release.total_length)

for credit in ma.get_release_lineup(451600):
    if credit.section is CreditSection.STAFF:
        print(credit.artist_name, credit.role)

# The title comes from the address of a version, the type from the release.
for version in ma.get_other_versions(451600):
    print(version.release_date, version.format, version.catalog_no)
```

## Lyrics

```py
text = ma.get_lyrics_by_song_id(songs[0].lyrics_id)
```

The result is `None` when the site has no lyrics for the song.

## Errors

An HTTP error status raises the error of the HTTP client. A reply with a good status that does not hold the asked data, such as a block page, raises `pymetal.UnexpectedPageError`.

---
[← Prev](index.md) · [Home](index.md) · [Next →](api_reference.md)
