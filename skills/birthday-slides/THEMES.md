# Themes

Each one is a small file in `themes/` with the colours, two Google fonts, background patterns, what drifts down the screen, how slides arrive and which tunes play. All artwork is drawn from it when the site is built.

| Theme | Feels like | Good for |
|---|---|---|
| `candy-door` | Warm, festive, a bit silly. Snow, string lights and doors that open like an advent calendar. | Birthdays near Christmas. This is the theme the skill came from. |
| `arcade` | Neon grid, chunky letters, extra lives. | Gamers, coders, anyone who still owns a console. |
| `beach-day` | Salt air, sun low over the water. | Summer birthdays, travellers, swimmers. |
| `confetti-pop` | Loud, bright, zero restraint. | Kids, surprise parties, friends who like noise. |
| `garden-party` | Fresh flowers, soft light, petals drifting past. | Spring birthdays, mums, grandmothers, brunch people. |
| `harvest` | Woodsmoke, falling leaves, second helpings. | Autumn birthdays, cosy people, Thanksgiving week. |
| `marigold` | Garlands, jewel colours, a house full of relatives. | Big families, Indian celebrations, anyone with a sari budget. |
| `midnight-gold` | Black tie. Quiet, glossy, grown-up. | Milestones: 30, 40, 50, 60 and up. |
| `scrapbook` | Lined paper, tape and handwriting. The photos do the talking. | Old friends, long-distance, a show made mostly of memories. |
| `storybook` | Crayon colours and gentle nights. | Little kids, first birthdays, new parents. |

## Choosing

Pick by the person, not the calendar. Someone who hates fuss gets `scrapbook` or `midnight-gold` even in December. Offer one safe choice, one that matches a hobby or a season, and one surprise.

## Making a new one

Copy the nearest file and change it. The keys:

- `colors`: `dark` and `lift` make night backgrounds, `main` is titles and labels, `light` is paper and light text, `accent` is the highlight, `second` a supporting colour, `ink` handwriting on labels, `soft` a pale tint. `main` has to be readable on `light` and on every background in `light`, and `accent` on both `dark` and `main`.
- `fonts`: a loud one and a handwritten or quiet one, both from Google Fonts.
- `light`: two to four backgrounds as `pattern colour colour`. Patterns: `stripes dots gingham rays grid waves scatter paper`.
- `night`: `hills sea grid bokeh scatter`.
- `motif`: `snowflake flower marigold leaf heart pixel shell confetti star`.
- `fall`: `dots`, `petals` or empty. `fallColors` goes with it.
- `trans`: how light slides arrive, in turn: `doors curtains push_left push_up fade flash`.
- `lights`: true hangs a string of bulbs on quiet slides.
- `tunes`: any of `jingle deck wish silent manger fellow saints ode twinkle lullaby sleeves`. Include a soft one (`silent manger lullaby sleeves`) for the quiet slides.
