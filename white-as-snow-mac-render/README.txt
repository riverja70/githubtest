WHITE AS SNOW | 1 Hour 4K - Mac render kit
1) python3 -c "import PIL" must work (use Still Waters Render/.venv/bin/python).
2) TEST=40 python3 render.py   -> "TEST 40s 1080p.mp4" quick check
3) nohup caffeinate -i python3 render.py > render.log 2>&1 &   -> "White as Snow - 1 Hour 4K.mp4" (~63 min, HEVC 22 Mb/s)
Layers were pre-built in the cloud (make_layers.py, make_bird.py); no need to rerun them.
Chapters + English verse .srt are written next to render.py.
Full kit (with layers, still, cover, music): https://d2ol7oe51mr4n9.cloudfront.net/user_3JcW77wf9pF7M24fYOO8Hrhzs4i/39a56d1a-3650-4a91-9ca2-61737d8d8193.zip (md5 b9ed6dfa78dec9076f0afa36e4fc47d7)
