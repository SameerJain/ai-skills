# What went wrong the first time

Everything here was a real complaint or a real bug. The template already handles the technical ones, so this is what to keep intact if you edit it.

## The show

- **One click, one thing.** Autoplay alone rushes people past the photo they wanted to look at. Clicking brings in one piece at a time, and autoplay stays an option with a speed control.
- **No numbers about the work.** "We went through 125 photos" is about the maker. Cut it.
- **One tune gets old in a minute.** Several short ones, changing halfway, stopped the complaints.
- **People want the bar gone.** It hides, and it comes back.
- **People want to jump.** The Slides button exists because somebody asked for it twice.
- **The gallery is half the present.** It is also where the embarrassing photo hides. Look at all of it.

## Phones

- **Turning an iPhone crashed the page. Twice.** The first fix hid the slides that were not showing, and it still crashed. The likely reason is that the stage was drawn at 1920 px and shrunk with `transform: scale`, so each moving piece could cost a layer at full size times the 3x screen. On touch devices the stage is now laid out at its real size with `zoom`, finished animations are dropped, pictures are phone-sized and only the neighbouring slides stay loaded. After a reload the show offers to pick up where it was.
- **Chrome on an iPhone is Safari underneath.** Testing in desktop Chrome's phone mode proves nothing about its memory.
- **There is no full-screen button to call on an iPhone.** Held upright, the button lays the show on its side to fill the screen instead.
- **People could not find the menu again.** A thin handle at the edge is not a button. A round menu button now stays in the corner whenever the bar is away.
- **No sound on an iPhone set to silent.** The page asks for playback audio, and sound starts only from the first tap. A hint says to turn it on.
- **Videos would not play after the first one.** Phones allow playback only after a tap, so all players are unlocked on the first tap.
- **Videos could not be tapped.** The decorated photo frames lay on top of them and took the tap. Only videos accept taps now.
- **The screen went dark in the middle.** Autoplay keeps the screen awake.
- **The menu lost its last button at 390 px.** It wraps to a second row now. Check narrow screens every time a button is added.

## Photos and video

- **Sideways photos.** Some old files carry no turn information. Look, and turn the file itself.
- **Cut-off heads.** Every crop needs a look. Set `focus`.
- **The same photo twice under two names.** The builder compares the pictures themselves.
- **Last names on badges, addresses on letters, ID numbers on screen for a second in a video.** Watch every clip to the end. Leave it out or blur a copy.
- **Photos carry the place they were taken.** The builder removes it.
- **One clip much louder than the rest.** All are brought to the same level.

## Publishing

- **The old version kept showing.** Files carry a version that changes with their contents.
- **A removed photo was still reachable by its address.** The builder deletes what the show no longer uses. Old deployments on the host may still have it, so delete those too.
- **Fonts and music have owners.** Everything here is free to share: Google fonts, and tunes in the public domain played by a small synth in `scripts/music.py`. Think before you swap in a hit song.
- **Test the live address**, then test it on a real phone. An emulator said yes to things a phone did not.
