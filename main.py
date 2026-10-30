from PIL import Image, ImageDraw, ImageFont
import tempfile
import os
from ffmpeg.ffmpeg import FFmpeg
from ffmpeg import progress
from ffmpeg import probe
import sys
from numpy import asarray
import numpy as np
import shutil
from cv2 import imshow
import time
import matplotlib.pyplot as plt
from alive_progress import alive_bar
from pprint import pprint
#TODO:
#   - use multiprocessing to convert and generate images simultaneously


sys.path.append(r"C:\ProgramData\chocolatey\lib\ffmpeg\tools\ffmpeg\bin")
input_video =  os.path.join(os.path.dirname(__file__), "input.mp4")
# First we need to take a video and turn it into images
# we will use ffmpeg for this and save the images to a temp folder
maxframes = probe(input_video)["streams"][0]["nb_frames"]
#darker -> brighter
asciiPallete = [" ", ".", "_", "-", "*", "+", "@"]
npascii = np.array(asciiPallete)
bins = np.linspace(0,1,len(npascii))
#with tempfile.TemporaryDirectory() as tempdir:
tempdir=""

input_frames = os.path.join(tempdir,"input_frames")
if(os.path.exists(input_frames)):
    shutil.rmtree(input_frames)
os.makedirs(input_frames)
output_frames = os.path.join(tempdir,"output_frames")
if(os.path.exists(output_frames)):
    shutil.rmtree(output_frames)
os.makedirs(output_frames)
print("Extracting frames into folder: " + input_frames)
ffmpeg = (
    FFmpeg()
    #.option("report")
    .input(input_video)
    .output(
        os.path.join(tempdir, r"input_frames\frame_%04d.png"),
        vf="scale=-2:64",
    )
)
with alive_bar(total = int(maxframes), manual=True) as bar:
    bar.title = "Extracting Frames"
    @ffmpeg.on("progress")
    def progression(progress):
        #print(f"{progress.frame} / {maxframes}")
        bar(progress.frame / int(maxframes)) 
    ffmpeg.execute()
#next for each pixel of each frame in the folder we check it's brightness and assign it a letter
with alive_bar(total=len(os.listdir(input_frames))) as bar:
    bar.title = "Converting to Ascii"
    for frame in sorted(os.listdir(input_frames)):
        frame = os.path.join(input_frames, frame)
        npimg = asarray(Image.open(frame).convert("RGB"), dtype=np.int32)
        Y = (3 * npimg[..., 0] + 10 * npimg[..., 1] + npimg[..., 2]) / 14   # perceived brightness, 0-255
        N = Y / 255.0
        #N is a single float brightness value for each pixel
        asciimage = Image.new("RGBA", (npimg.shape[1]*8, npimg.shape[0]*8), color=(0,0,0))
        d1 = ImageDraw.Draw(asciimage)
        #digitize takes that float and assigns it to a "bin" aka an index in the asciipallete array
        idx = np.digitize(N, bins)-1
        chars = npascii[idx]
        it = np.nditer(chars, flags=["multi_index"])
        for x in it:
            d1.text((it.multi_index[1]*8, it.multi_index[0]*8), str(x))
        asciimage.save(os.path.join(output_frames, f"{os.path.basename(frame)}_array.png"))
        bar()
        
        
    

    
        