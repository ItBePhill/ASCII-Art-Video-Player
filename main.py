from PIL import Image
import tempfile
import os
from ffmpeg.ffmpeg import FFmpeg
input_video =  "input.mp4"
# First we need to take a video and turn it into images
#we will use ffmpeg for this and save the images to a temp folder
with tempfile.TemporaryDirectory() as tempdir:
    print("Creating frames in folder: " + tempdir)
    ffmpeg = (
        FFmpeg()
        .option("i")
        .input(input_video)
        .output(
            os.path.join(tempdir, r"frames/frame_%04d.png")
        )
    )
    ffmpeg.execute()