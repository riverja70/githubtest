Alone with God | 1-hour instrumental worship for prayer - Mac 4K render kit
Music: copy the 10 Suno WAVs (Dropbox "Still Waters/Alone with God") into ./music  (or MUSIC=<folder>)
File names must contain the track titles (Be Still, Solitary Place, Apart to Pray, Closet, Waiteth, Secret Place, Under His Wings, Still Small Voice, Thou Art with Me, Never Leave).
1) Quick check:  TEST=60 python3 render.py   -> "TEST 60s 1080p.mp4"
2) Full 4K:      python3 render.py           -> "Alone with God - 1 Hour 4K.mp4" (hevc_videotoolbox 22 Mbps, ~10 GB)
   ENC=x264 uses libx264 (slower).
Also writes "Chapters (copy into description).txt" and "Alone with God verses (English subtitles).srt". Needs ffmpeg, Pillow, numpy. Keep ~20 GB free.
