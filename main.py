from PIL import Image, ImageDraw, ImageFont, ImageTk
import tkinter as tk
import tempfile
import os
from ffmpeg.ffmpeg import FFmpeg
from ffmpeg import probe
import sys
from numpy import asarray
import numpy as np
import shutil
import time
import matplotlib.pyplot as plt
from alive_progress import alive_bar
from pprint import pprint
from fractions import Fraction
#TODO:
#   - colour tiles before they are rendered
#   - get output directly from ffmpeg
TileSize = 8
WindowSize = [1920,1080]
sys.path.append(r"C:\ProgramData\chocolatey\lib\ffmpeg\tools\ffmpeg\bin")
input_video =  os.path.join(os.path.dirname(__file__), "input3.mp4")
# First we need to take a video and turn it into images
# we will use ffmpeg for this and save the images to a temp folder
videoprobe = probe(input_video)
maxframes = videoprobe["streams"][0]["nb_frames"]
fps = Fraction(int(videoprobe["streams"][0]["avg_frame_rate"].split("/")[0]), int(videoprobe["streams"][0]["avg_frame_rate"].split("/")[1]))
print(fps)
#darker -> brighter
asciiPallete = [".", "*", "+", "&"]
npascii = np.array(asciiPallete)
def htrgb(hexcode):return tuple(int(hexcode.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
colourPallete= [htrgb("#0D3D35"),htrgb("#197772"),htrgb("#409194"),htrgb("#2EDDAC")]
font = ImageFont.load_default(TileSize)
asciitiles = np.zeros((len(asciiPallete), TileSize, TileSize), dtype=np.uint8)
#create a tile for each ascii character
for i, char in enumerate(asciiPallete):
    tile = Image.new("L", (TileSize,TileSize), 0)
    txt = ImageDraw.Draw(tile)
    txt.text((TileSize/2,TileSize/2), char, fill=255, font=font, anchor="mm")
    imgarr = np.asarray(tile)
    #pprint(imgarr)
    asciitiles[i] = imgarr
        


bins = np.linspace(0,1,len(npascii))
#with tempfile.TemporaryDirectory() as tempdir:
tempdir=""
#we remove the folders before remaking them.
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
    .option("hwaccel", "d3d11va")
    .input(input_video)
    .output(
        os.path.join(tempdir, r"input_frames\frame_%04d.png"),
        vf="scale=-2:128:flags=neighbor",
        
    )
)
with alive_bar(total = int(maxframes), manual=True) as bar:
    bar.title = "Extracting Frames"
    @ffmpeg.on("progress")
    def progression(progress):
        #print(f"{progress.frame} / {maxframes}")
        bar(progress.frame / int(maxframes)) 
    video = ffmpeg.execute()
#next for each pixel of each frame in the folder we check it's brightness and assign it a letter
root = tk.Tk()
root.geometry(f"{WindowSize[0]}x{WindowSize[1]}")
label1= tk.Label(root)
label1.pack()
frames = []
with alive_bar(total=len(os.listdir(input_frames))) as bar:
    bar.title = "Converting to Ascii"
    for frame in sorted(os.listdir(input_frames)):
        frame = os.path.join(input_frames, frame)
        npimg = asarray(Image.open(frame).convert("RGB"), dtype=np.int32)
        Y = (3 * npimg[..., 0] + 10 * npimg[..., 1] + npimg[..., 2]) / 14   # perceived brightness, 0-255
        N = (Y / 254.0) ** .75
        #N is a single float brightness value for each pixel
        #digitize takes that float and assigns it to a "bin" aka an index in the asciipallete array
        idx = np.digitize(N, bins)-1
        colourarr = np.array(colourPallete, dtype=np.uint8)
        asciimage = asciitiles[idx].transpose(0,2,1,3).reshape(idx.shape[0]*TileSize, idx.shape[1]*TileSize)
        ratio = min(WindowSize[0]/npimg.shape[1], WindowSize[1] / npimg.shape[0])
        size = (int((npimg.shape[1] * ratio)), int((npimg.shape[0] * ratio)) )
        im = Image.fromarray(asciimage).resize(size)
        gray = np.asarray(im)
        levels = np.digitize(gray, [64, 128, 192])
        im = Image.fromarray(colourarr[levels])
        # final = ImageTk.PhotoImage(im)
        # label1["image"]= final
        # root.update()
        frames.append(im)
        bar()
with alive_bar(total=len(frames)) as bar:
    bar.title = "Playing..."
    for frame in frames:
        f = ImageTk.PhotoImage(frame)
        label1["image"]= f
        root.update()
        time.sleep(float(fps) / 1000)
        bar()

   