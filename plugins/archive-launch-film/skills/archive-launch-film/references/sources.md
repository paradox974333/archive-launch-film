# Where the footage comes from

## Collections that work

| collection | what it has | licence |
|---|---|---|
| `prelinger` (Prelinger Archives) | 1920s-1980s industrial, educational and advertising films: offices, factories, telephone exchanges, early computers, cities, schools | about 1,900 items carry a public domain or CC0 licence field; `search` only returns those |
| `nasa`, `jsc-pao-video-collection`, `nasa-apollo-multimedia-gallery` | launches, mission control, astronaut training, Earth from orbit; the Mercury/Gemini/Apollo HD Resource Reel (`MercuryGeminiApolloHdResourceReel`) has 720p masters | US government works; NASA asks to be credited and not to be shown as endorsing a product |
| `FedFlix` | US government films (National Archives, agencies) | US government works |
| `ephemera` | short commercial and amateur films | check each item |

Good searches: typewriter, switchboard, telephone operator, keypunch, computer, control room,
assembly line, bridge construction, laboratory, drafting, printing, linotype, radar, airport,
classroom, city street, harvest, ship, rocket.

Films that were good in the example film: `OnGuard1956` (SAGE computer rooms, colour),
`Operator1949_4` (switchboard operators), `basic_typing_1` (hands at a typewriter),
`Typesett1960` (linotype rooms), `MasterHa1936` (machinists, 1936), `Bridging1937` (Bay Bridge
workers on the cables), `Nationat1951` (telephone exchanges), `logic_by_machine_1` (computer
rooms), `ATripDownMarketStreet_HD` (San Francisco 1906, CC0), and the NASA HD reel.

## Checking a licence

`find_footage.py files <id>` prints the item's licence. Free means one of:
`creativecommons.org/licenses/publicdomain/`, `publicdomain/zero/1.0/` (CC0),
`publicdomain/mark/1.0/` (Public Domain Mark), or a US government collection. Anything else
(CC BY, CC BY-NC, no licence field on a non-government item) is out. Keep `sources/<id>.json`:
the rights record is built from it.

## Practical notes

- Most Prelinger items are 640x480 h.264. Upscaled to 1080 with grain they look right for this
  style; don't promise 4K.
- Many transfers have black bars, a pillarbox inside 16:9, or rounded gate corners: use
  `"crop": "auto"` in shots.json.
- NASA's HD masters are .mov/.mxf files of 1-40 GB. Don't download them: give the shot a `"url"`
  to the master and cut_clips.py seeks into it over HTTP. Find times on the small mp4 of the same
  item (same timeline).
- Old films use dissolves. A dissolve has no hard cut, so the cutter can't see it; the edge
  check after rendering will.
- Look at what is in the frame: clocks, signs and products often carry brand names
  (an IBM wall clock, a Holiday Inn sign). Leave those shots out.
