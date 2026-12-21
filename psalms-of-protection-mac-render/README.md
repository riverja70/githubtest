# Psalms of Protection 3h "Under the Shadow" (Mac render kit)
Desert lone tree at sunset (Jose approved motion v2: clouds drift one way behind the tree). All free, no credits.
Music: StudioDisk "Psalms of Protection 3 Hour/music/Psalms of Protection music mix 3H.m4a" (3:04:17, 41 cleared songs). Chapters.txt here = its song starts.
Render only after Jose's Private claim test of the mix is clean (or claimed songs swapped).

1. Motion loop (120 s seamless, dissolve reset built in):
   `python desert_drift.py "Desert tree 4K still.png" "Desert sky plate 4K.png" loop4k.mp4 3840 120 24`
   Check: frame 0 vs last frame nearly identical; mean frame diff over 10 s > 2/255 (motion visible).
2. Title intro (Psalm 91:1, random-order blur letters, house standard), first 12 s of the loop:
   `FONTS=./ python intro_pp.py loop4k.mp4 intro4k.mp4 random 0 3840`
3. Tail of the loop after the intro: loop4k 12 s -> 120 s (re-encode, same settings), so intro -> tail -> loop -> loop ... is seamless.
4. First frame = "FINAL cover UNDER THE SHADOW (4K, first frame).jpg" held ~1 s (hover hook), then the intro.
5. Overlays (libass, use the STATIC fonts in this folder: CormorantGaramond-Bold-static.ttf, Montserrat-SemiBold-static.ttf; libass ignores variable fonts):
   - verses: `python make_verses_ass.py Chapters.txt verses.ass 11058` (14 gold KJV cards, 22 s each, every ~13 min, centred over the sky, avoid song starts)
   - track stamps: reuse the 8h kit "StudioDisk/8 Hour Sleep Video/kit/make_stamps_ass.py" (random-order letters, blur->sharp, soft fade), placed LOWER LEFT on the sand (sun is lower right), song names from Chapters.txt, start ~2 s after each song start. Stamps are song names (not KJV), as in our other long videos.
   - last 20 s text-free.
   Burn: `-vf "ass=verses.ass:fontsdir=.,ass=stamps.ass:fontsdir=."`
6. Final: 3840x2160 24 fps, music as audio from 0:00 (48 kHz AAC 256k, no loudnorm, -c:a aac -b:a 256k from the m4a or copy), length = music length + 1 s. 60 s check clip (0:00-0:30 + a verse card + a stamp) first, then full render.
   Save: StudioDisk "Psalms of Protection 3 Hour/Under the Shadow - 3 Hours 4K.mp4" + Chapters.txt (+1 s if the cover second shifts the audio; keep audio starting at 0:00 so chapters stay as is) + covers.
