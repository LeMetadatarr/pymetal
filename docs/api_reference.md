# Reference
<!-- agent-hint
covers: functions, models, enums, Client, random_band
source: pymetal/endpoints/, pymetal/models.py, pymetal/http.py, pymetal/archives.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: getting_started.md
-->

## Details

| Call | Result |
| :--- | :--- |
| `get_band(band_id)` | `Band` |
| `get_band_by_url(url)` | `Band`, only on `MetalArchives` |
| `get_lineup(band_id)` | list of `LineupMember` |
| `get_band_recommendations(band_id)` | list of `BandRecommendation`, the "Similar artists" tab |
| `get_links(entity_id, entity_type="band")` | list of `ExternalLink`, for a `band` or a `label` |
| `get_discography(band_id)` | list of `Release` without tracks, `release_date` is the year |
| `get_release(release_id)` | `(Release, list of Song, list of TrackAppearance)` |
| `get_release_lineup(release_id)` | list of `ReleaseLineup` |
| `get_other_versions(release_id)` | list of `Release` |
| `get_artist(artist_id)` | `Artist` |
| `get_label(label_id)` | `Label` |
| `get_lyrics_by_song_id(song_id)` | text or `None` |
| `get_lyrics(song_title="", band_name="", release_type=None)` | texts of the first 200 songs of that search |

## Search

```py
search_bands(band_name="", *, exact_band_match, genre, country, year_from, year_to, status,
             themes, location, label, indie_label, band_notes, index, page_size, paginate)

search_albums(band_name="", release_title="", *, exact_band_match, exact_release_match,
              year_from, year_to, month_from, month_to, country, location, label, indie_label,
              catalog_number, identifiers, recording_info, description, notes, genre,
              release_type, release_format, index, page_size, paginate)

search_songs(song_title="", *, exact_song_match, band_name, exact_band_match, release_title,
             exact_release_match, lyrics, genre, country, release_type, excluded_release_types,
             index, page_size, paginate)
```

`country` is a code such as `PT`, or a list of codes. `status`, `release_type` and `release_format` are lists of names or of the site's numbers. One value needs no list. A name that pymetal does not know is left out with a warning, and a filter of unknown names only does not filter. The names are in `pymetal.locators`. `excluded_release_types` removes results by their type name after the search.

## Browse

The calls that give rows read all pages unless `paginate=False`. The page size is 500.

| Call | Result |
| :--- | :--- |
| `browse_bands_by_country(code)` | `BandSearchHit` for each band of a country |
| `browse_bands_by_genre(slug)` | the same for a genre of `list_genre_slugs()` |
| `browse_bands_by_letter(letter)` | the same for `A` to `Z`, `NBR` (digits) or `~` (other) |
| `browse_labels_by_country(code)`, `browse_labels_by_letter(letter)` | short `Label` rows; `get_label()` gives the rest |
| `browse_reviews(year=None, month=None)` | `Review` rows of one month, by default this month |
| `get_band_reviews(band_id)` | `Review` rows of a band, best rating first, without `band_name` |
| `get_upcoming_releases()` | `UpcomingRelease` |
| `get_rip_artists()` | `RIPArtist` |
| `list_countries()` | `dict` of code and name |
| `list_genre_slugs()` | 23 genre names |

## Models

| Model | Fields |
| :--- | :--- |
| `Band` | `ma_id`, `name`, `url`, `country`, `location`, `status`, `formed_in`, `years_active`, `genres`, `themes`, `current_label_id`, `current_label_name`, `last_label_id`, `last_label_name`, `comment`, `logo_url`, `photo_url`, `audit` |
| `Release` | `ma_id`, `title`, `url`, `type`, `release_date`, `label_id`, `label_name`, `catalog_no`, `format`, `format_raw`, `version_description`, `limitation`, `reviews_count`, `reviews_avg_percent`, `notes`, `band_ids`, `cover_url`, `total_length`, `audit` |
| `Song` | `ma_id`, `title`, `length`, `lyrics_id` |
| `TrackAppearance` | `release_id`, `song_id`, `band_id`, `track_no`, `disc_no`, `title_override`, `length`, `is_bonus`, `is_instrumental` |
| `LineupMember` | `band_id`, `artist_id`, `artist_name`, `role`, `status`, `date_from`, `date_to` |
| `ReleaseLineup` | `release_id`, `band_id`, `artist_id`, `artist_name`, `role`, `section`, `credit_note` |
| `Artist` | `ma_id`, `alias`, `real_name`, `url`, `country`, `gender`, `born`, `died`, `died_of`, `place_of_origin`, `photo_url`, `biography`, `audit` |
| `Label` | `ma_id`, `name`, `url`, `country`, `status`, `address`, `phone`, `email`, `website`, `styles`, `founding_date`, `sub_labels`, `parent_label_id`, `parent_label_name`, `online_shopping`, `logo_url`, `audit` |
| `Audit` | `added_by`, `modified_by`, `added_on`, `last_modified_on` |

The search results are `BandSearchHit`, `AlbumSearchHit` and `SongSearchHit`. The enums are `BandStatus` (`Active`, `Split-up`, `On hold`, `Unknown`, `Changed name`, `Disputed`), `ReleaseType` and `ReleaseFormat` with the words of the site, `LineupStatus` (`current`, `past`, `last_known`, `live`, `guest_session`) and `CreditSection` (`band`, `guest`, `staff`). To find the current members, read `status`, not an empty `date_to`.

## `random_band`

`ma.random_band(genre=None, max_attempts=20, sleep_between=0.3)` asks the site for a random band. `genre` is one of `pymetal.locators.GENRES`; "Death Metal" counts as `death`. Another word raises `ValueError`.

With a genre it asks again until a band matches. After `max_attempts` it returns the last band that it got, which can be of another genre, and logs a warning: check `band.genres`. When no attempt gets a band, it raises the last error.

## `Client`

```py
Client(base_url="https://www.metal-archives.com/", impersonate="chrome123", cache_ttl=300.0, cache_size=512)
client.get(path, params=None, use_cache=True)
client.get_json(path, params=None)
```

---
[← Prev](getting_started.md) · [Home](index.md) · [Next →](advanced_usage.md)
