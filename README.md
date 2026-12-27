# Animated Dot Portrait ✨

Turn a photo into a glowing dot portrait video and animated SVG.

## Output

<img src="assets/profile.svg" width="420" alt="Animated dot portrait">
<img src="assets/preview.png" width="420" alt="Final video frame">

## Setup (Windows)

1. Install [Python](https://www.python.org) and tick "Add Python to PATH".
2. Install the libraries and ffmpeg:

```
python -m pip install numpy pillow
winget install --id Gyan.FFmpeg.Shared -e
```

3. Restart VS Code, then check ffmpeg:

```
ffmpeg -version
```

## Run

Put your `photo.png` next to `build.py`, then open the project folder:

```
cd path\to\your\project
python build.py
```

With your own name and tagline:

```
python build.py photo.png "Your Name" "Your tagline"
```

Rendering can take several minutes. It is done when you see the dot count, for example `15246 dots`.

## View the result

```
start assets\portrait.mp4
explorer assets
```

## Make a smaller video

```
ffmpeg -i assets\portrait.mp4 -vf scale=720:-2 -crf 28 portrait_small.mp4
```

## Troubleshooting

If `python` is not found, use the full path to Python:

```
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" build.py
```

## Built with
Python, Pillow, NumPy, ffmpeg
