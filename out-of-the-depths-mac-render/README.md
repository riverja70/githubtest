# Out of the Depths - 1 Hour (Mac render kit)
- ravine_loop_v2.py: seamless 12s motion loop (Jose approved v2). `ODDIR=<this folder>/ python ravine_loop_v2.py loop4k.mp4 3840 12 24`
- intro_od.py: title intro (random-order blur letters, Psalm 130:1). `FONTS=<this folder>/ python intro_od.py loop4k.mp4 intro4k.mp4 random 110 3840`
- Background 2 - 4K.jpg = background; Cover B files = thumbnail + first frame.
Final = first frame (cover, ~1s) -> intro 12s -> loop repeated to music length; music = clean Batch 3 songs + track stamps (libass, random-order letters).
