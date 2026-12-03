# Handing the film over and publishing it

## Files

- `out/film-16x9.mp4`, `-9x16`, `-1x1`: masters (CRF 18; grain makes them 100+ MB a minute).
- `out/film-*-web.mp4` from `encode_web.py`: under 20 MB, for uploads with size caps and for
  embedding on a site (`<video controls playsinline preload="none" poster=…>`; use a frame with
  no words on it as the poster, so the page doesn't say the film's first line twice).
- `RIGHTS.md`: every shot's source, second and licence, plus the music.

## Where each format goes

| platform | file | limits worth knowing |
|---|---|---|
| YouTube | 16:9 master | any length; put the credits in the description |
| YouTube Shorts | 9:16 master | up to 3 min; "#Shorts" in the title helps |
| X | 16:9 web copy | 140 s on free accounts, 512 MB |
| LinkedIn | 16:9 or 1:1 | 10 min |
| Instagram Reels, TikTok | 9:16 | keep words out of the top ~250 px and bottom ~330 px |
| a website | 16:9 web copy | `preload="none"`, poster, credits under the player |

## Credit line

Footage: Prelinger Archives and NASA, via the Internet Archive (archive.org), public domain.
Music: <composer>, <piece>, played by <performer> (<licence>).

## Posting

Posting puts words and a film in public under the user's name. Ask which accounts to use and post
only there; if the user rules a platform out, don't post on it. Write a short post that adds
something the film doesn't say (what the product does, where to get it), not the film's own lines.
