# When You Don't Know What to Pray - 1 Hour 4K (Romans 8:26)

Kit for the Mac render. Output folder: StudioDisk "When You Dont Know What to Pray 1 Hour/".

1. Loops (4K, 20 s, seamless, 24 fps), run from this folder with WDIR set to this folder + "/":
   WDIR="$PWD/" python forest_loop.py kneel loop_kneel_4k.mp4 3840 20 24
   WDIR="$PWD/" python forest_loop.py path  loop_path_4k.mp4  3840 20 24
2. Intro (12 s, random-letter title, Romans 8:26), FONTS must point to the folder with CormorantGaramond.ttf:
   FONTS=<fonts dir>/ python intro_sp.py loop_kneel_4k.mp4 intro_4k.mp4 random 880 3840
3. Video timeline: cover still "Cover THE SPIRIT (4K, first frame).jpg" held 1 s and crossfaded (1 s) into the intro,
   then the kneel loop continues; after that ALTERNATE kneel / path segments of ~5 min each (whole loops) with 2 s crossfades.
4. Music: CLEAN songs only (see plan in the thread). Track stamps animate letter by letter (8h kit make_stamps_ass.py), lower right.
5. Export 4K H.264, 48 kHz audio, + Chapters.txt + Upload notes.md. First a 60 s check clip.
