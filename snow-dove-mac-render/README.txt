BE AT REST | Snow Dove 1 Hour - Mac 4K render kit
1) Quick check:  TEST=60 python3 render.py   -> "TEST 60s 1080p.mp4"
2) Full 4K:      python3 render.py           -> "BE AT REST - Snow Dove 4K.mp4" (~64 min, hevc_videotoolbox 22 Mbps, ~10.5 GB)
   (ENC=x264 python3 render.py uses libx264 instead of the Apple encoder; slower)
Also writes "Chapters (copy into description).txt".
Needs ffmpeg, Pillow, numpy. Keep ~25 GB free.
