---
name: birthday-slides
description: Turn a folder of photos and videos into a birthday website someone can open from a text message. Click-through or autoplay slides with music, jokes, an awards show, a sing-along with candles, and a gallery of every photo at the end. Use when someone wants a birthday slideshow, a photo surprise, a tribute or an anniversary page for a person they know. Asks the right questions first, has ten themes, works on phones.
---

# Birthday slides

You are making a present. The person opening the link should laugh at something only their family would know, and then tear up once. The code here already handles animation, music, phones and the gallery. Your work is knowing the person, choosing the photos and writing the lines.

Paths below are relative to this folder. Work in a new folder of the user's, never inside this one.

## 1. Ask

Read [QUESTIONS.md](QUESTIONS.md) and ask the first round in one go. Use the structured question tool if you have one. Skip anything the user already told you. If the birthday is today or tomorrow, ask only the first round and get a version online early.

Write the answers down in a short `brief.md` in the user's folder. Anything on the "never mention" list goes into `never_say` in `show.json`, and the builder will refuse to build a page that says it.

## 2. Look at every photo

```bash
python scripts/photos.py "<their folder>" --out sheets
```

Open every sheet. Sort the photos into three groups: **slides** (sharp, faces visible, tells a story), **gallery** (nice, nothing to say about it) and **out**.

Put in the out group, without waiting to be asked: anything unflattering, swimwear or bedroom shots, other people's children, strangers as the subject, letters, IDs, screens, addresses, name badges with a last name, and near-copies of a better shot. List these files in `skip`, and tell the user what you left out and why in one line per group.

Do not guess who is who. If a joke depends on a person's name or relation, ask.

## 3. Let them pick a theme by looking

Read [THEMES.md](THEMES.md), choose the three that fit the person best, and build the opening in each with their real title and a real photo:

```bash
python scripts/build.py show.json --out preview/arcade --theme arcade --no-music
python scripts/check.py preview/arcade --quick
```

Show the three pictures side by side. Do not ask someone to choose from names alone. No theme fits? Copy a file in `themes/`, change the colours and fonts, and keep the contrast strong.

## 4. Write the show

Write `show.json`. [SLIDES.md](SLIDES.md) has every layout and a full example.

**Shape.** Tease, greeting, jokes, years going by, an awards show or a video, one quiet slide, everybody sings, big finish. Twelve to twenty-two slides is about three to five minutes.

**Lines.** Short enough to read in two seconds. Say something the photo does not. "Favorite attraction: each other" is a line. "Fun times in New York!" is not. Tease habits, never looks, weight, age or exes. One sincere moment lands better than five.

**Facts.** Use a year or a place only if the photo's date or the user gives it to you. Never invent a memory.

**Order.** Go by the photo dates unless the user says otherwise, and check that events people remember, like a graduation or a move, come in the right order.

## 5. Build and check

```bash
python scripts/build.py show.json --out site
python scripts/check.py site --preview
python scripts/check.py site --serve
```

`check.py` finds broken things on a computer, a phone and a phone on its side. It cannot see a bad crop. Open its three sheets and look for: a head cut off (set `focus`), the wrong photo for the caption, two photos that look the same on one slide, and text that is hard to read. Fix, rebuild, look again.

Let the user click through it themselves before it goes online.

## 6. Put it online

Ask before you publish. Say plainly that anyone with the link can open it, and that search engines are asked to stay away.

Set `url` in `show.json` to the final address so the link preview works in messages, rebuild, then make `preview.jpg` again. The site is a plain folder, so any static host works. `vercel.json` with strict security headers is included:

```bash
cd site && npx vercel deploy --prod
```

Then open the live address yourself: every photo, every video, the gallery. Ask the user to try it on a real phone with the sound on and turn the phone sideways once. Give them the link last.

[LESSONS.md](LESSONS.md) lists what went wrong the first time this was built. Read it before you change anything in `template/`.

## When they ask for a change

Edit `show.json`, build, check, publish. Batch several requests into one round. If something can go out now and the rest later, do that and say so.
