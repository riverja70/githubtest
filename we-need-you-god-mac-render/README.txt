We Need You, God | 1-hour instrumental worship for prayer - Mac 4K render kit
Music: copy the 10 Suno WAVs (Dropbox "Still Waters/We need you God") into ./music  (or MUSIC=<folder>)
1) Quick check:  TEST=60 python3 render.py   -> "TEST 60s 1080p.mp4"
2) Full 4K:      python3 render.py           -> "We Need You God - 1 Hour 4K.mp4" (~58.5 min, hevc_videotoolbox 22 Mbps, ~9.7 GB)
   COVER=B python3 render.py uses the LORD, HELP ME opening cover. ENC=x264 uses libx264 (slower).
Also writes "Chapters (copy into description).txt". Needs ffmpeg, Pillow, numpy. Keep ~20 GB free.
