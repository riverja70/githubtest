COME UNTO ME | 1 Hour 4K wisteria garden - Mac render kit
1) Use the Pillow venv: /Volumes/StudioDisk/Channel materials/Still Waters Render/.venv/bin/python (or any python with Pillow + numpy).
2) TEST=40 python render.py   -> "TEST 40s 1080p.mp4" quick check (downloads the music mix the first time, md5 checked)
3) nohup caffeinate -i python render.py > render.log 2>&1 &   -> "Come Unto Me - 1 Hour 4K.mp4" (~63.6 min, HEVC 22 Mb/s, 24 fps)
Background = random chain of 10 s return-to-pose roller clips (clips/r1 r2 moves, r3 calm), seamless joins, upscaled to 4K.
Overlays: cover (first frame) -> white fade, scrolling KJV verses centre-left on a soft dark panel, track stamps lower-left,
CTA cards at 20 and 40 min top-right, last ~20 s text-free. Chapters file written next to render.py.
