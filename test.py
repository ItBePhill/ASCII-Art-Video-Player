import json
import subprocess

import numpy as np
from ffmpeg.ffmpeg import FFmpeg
import ffmpeg.progress


def probe(path):
    """Get width/height/fps using ffprobe."""
    out = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate",
            "-of", "json", path,
        ],
        capture_output=True, check=True, text=True,
    ).stdout
    s = json.loads(out)["streams"][0]
    num, den = map(int, s["r_frame_rate"].split("/"))
    return s["width"], s["height"], num / den


def main():
    width, height, fps = probe("input.mp4")

    ffmpeg = (
        FFmpeg()
        .option("y")
        .input("input.mp4")
        .output(
            "pipe:1",
            {"codec:v": "rawvideo"},
            an=None,           # drop audio (the video equivalent of vn)
            f="rawvideo",
            pix_fmt="rgb24",   # 3 bytes per pixel
        )
    )

    @ffmpeg.on("progress")
    def on_progress(progress):
        print(progress)

    raw = ffmpeg.execute()

    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, height, width, 3)
    print("Resolution:", width, "x", height)
    print("Frame rate:", fps)
    print("Number of frames:", frames.shape[0])


if __name__ == "__main__":
    main()