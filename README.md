# The Arrival 2026 – Lower Third Maker

Windows app: type a church or choir name (+ optional place), click **Generate video**,
and get the Santa-sleigh "Come Aboard!" lower third as a green-screen MP4
(or transparent ProRes .mov). 1920×1080, 30 fps, 8.6 s.

- Download: the `.exe` from the latest Release (or the build artifact of the Actions run).
- Windows may show "Windows protected your PC" (unsigned app): click **More info → Run anyway**.
- First start takes a few seconds (the one-file exe unpacks itself).

## Developers
```
pip install -r requirements.txt
python app.py                                   # GUI
python lowerthird.py "Name" "Place" out.mp4     # command line (green|alpha as last arg)
```
The exe is built by `.github/workflows/build.yml` on a Windows runner with PyInstaller;
pushing a tag `v*` publishes a Release. Fonts: Cinzel and Berkshire Swash (SIL OFL, see fonts/).
