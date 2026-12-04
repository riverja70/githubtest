# A Shelter for Me | 1 Hour (Psalm 61:3) - Mac 4K render kit

1. Copy this folder to `/Volumes/StudioDisk/You Are My Shelter 1 Hour/kit`.
2. Download the music mix (1:05:25, AAC 256k 48k, md5 1e3040accd68c0975c21cead85c3678d):
   `curl -L -o mix.m4a "https://d2ol7oe51mr4n9.cloudfront.net/user_3JcW77wf9pF7M24fYOO8Hrhzs4i/e339f92c-e1f2-4a45-9164-6681b4e2074c.mp3"`
   (the file is really .m4a; check with `md5 mix.m4a`)
3. `python3 make_assets.py` (needs Pillow; use "Still Waters Render/.venv/bin/python" if system python lacks it)
4. `TEST=40 python3 render.py` -> check `TEST 40s 1080p.mp4`
5. `nohup caffeinate -i python3 render.py > render.log 2>&1 &` -> `A Shelter for Me - 1 Hour 4K.mp4` (HEVC 22 Mb/s, ~11 GB)

clip.mp4 = Seedance 2.5 4K final (start image only), looped with a 2 s self-crossfade.
Frame 1 = cover (cover_4k.jpg). Track stamps from stamps.tsv (KJV titles). Scrolling KJV shelter verses upper left.
CTA banners at 20 and 40 min. Last 20 s text-free.
