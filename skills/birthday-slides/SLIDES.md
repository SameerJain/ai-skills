# show.json

```json
{
  "name": "Robin",
  "title": "Happy Birthday, Robin!",
  "blurb": "Four minutes. Turn the sound on.",
  "theme": "garden-party",
  "photos": "photos",
  "door": "14",
  "icon": {"src": "robin-laughing.jpg", "focus": [0.5, 0.3]},
  "skip": ["IMG_2041.jpg"],
  "never_say": ["forty", "Lastname"],
  "slides": [
    {"layout": "title", "title": "June 14th.", "sub": "Clear your schedule."},
    {"layout": "hello", "lines": ["Happy", "Birthday", "Robin!"], "photo": "twirl.jpg"},
    {"layout": "row", "title": "Never met a hill they didn’t climb", "photos": [
      {"src": "hill1.jpg", "caption": "a small one", "focus": [0.5, 0.2]},
      {"src": "hill2.jpg", "caption": "this one, twice"}]},
    {"layout": "message", "photo": "us.jpg", "lines": ["All these years.", "You’re the best\npart of them."]},
    {"layout": "sing"},
    {"layout": "finale", "lines": ["Happy Birthday,", "Robin!"], "joke": "Same time next year?", "from": "Love, all of us"}
  ]
}
```

## Settings

| Key | What it does |
|---|---|
| `name`, `title` | Needed. The name is sung. |
| `theme` | See [THEMES.md](THEMES.md). |
| `photos` | Folder beside `show.json`. Everything in it goes in the gallery unless it is in `skip`. |
| `door` | Number or letter on the opening card, usually the day of the month. |
| `start` | Words under the card. |
| `icon` | Browser tab picture. |
| `blurb`, `url` | Text and address for the preview when the link is shared. |
| `skip`, `never_say` | Photos to keep out of the gallery, and words the page may never contain. `skip` does not stop you using a photo on a slide. |
| `pace` | `1` is normal. `1.3` gives more time with each photo, `0.8` less. |
| `gallery` | `false` for no gallery. |
| `music` | Leave out for the theme's tunes, `"none"`, or `[{"file": "song.mp3", "mood": "jolly"}]` with `jolly` or `soft`. |
| `videos` | Extra videos for the gallery, same form as below. |

A photo is a file name, or `{"src", "caption", "focus": [across, down], "alt"}`. `focus` is the point to keep when the picture is cropped, from 0 to 1.

## Layouts

| Layout | What you see | Fields |
|---|---|---|
| `title` | Big words on a night background | `title`, `sub` |
| `hello` | The greeting, with their best photo | `lines` (2 or 3), `photo` |
| `photo` | One large photo and a line | `title`, `photo` |
| `row` | 1 to 4 photos with captions | `title`, `photos`, `confetti` |
| `collage` | 3 to 5 photos piling up | `title`, `photos`, `soft` |
| `flash` | Camera flash, then a close-up and a punchline | `title`, `photo`, `closeup`, `punchline` |
| `curtain` | The curtain opens on a new part | `title`, `sub` |
| `award` | A prize and 1 to 3 photos of evidence | `title`, `photos` |
| `video` | A clip with timed captions, then a photo if you want | `title`, `video`, `lines` (`[text, from, to]`), `photo` |
| `message` | The quiet one | `lines` (1 to 3), `photo` |
| `sing` | Cake, words that light up, candles blown out | `wish` |
| `finale` | Wall of photos, then the last words and the gallery button | `lines`, `joke`, `from`, `wall` |

A video is `{"src", "start", "length", "volume", "caption", "cover", "tall"}`. Seconds for `start`, `length` and `cover`. `volume` from 0 to 1, silent if left out; the music dips while a clip plays. `tall` for a video filmed upright. The whole clip goes in the gallery.

`\n` breaks a line. Long titles shrink to fit, but short ones look better.

Each piece that arrives is one click. On autoplay the same pieces run on a clock.
