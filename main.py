from ffmpeg import probe
import ffmpeg
from fractions import Fraction
import numpy as np
import math
import os
import shutil
import subprocess
import tkinter as tk
import tkinter.font as tkfont
from PIL import Image, ImageTk, ImageDraw, ImageFont
from datetime import datetime, timedelta
import time
class VideoData():
    def __init__(self, name, filename, framerate, width, height, duration):
        self.mName = name
        self.mFileName = filename
        self.mFrameRate = framerate
        self.mFrameTime = 1000 / framerate 
        self.mWidth = width
        self.mHeight = height
        self.mDuration = duration
    @staticmethod
    def CreateNew(filename):
        try:
            videoprobe = ffmpeg.probe(filename)
        except ffmpeg.Error as e:
            print(e)
        else:
            framerate = float(Fraction(int(videoprobe["streams"][0]["avg_frame_rate"].split("/")[0]), int(videoprobe["streams"][0]["avg_frame_rate"].split("/")[1])))
            width = int(videoprobe["streams"][0]["width"])
            height = int(videoprobe["streams"][0]["height"])
            duration = float(videoprobe["streams"][0]["duration"])
            videodata = VideoData(os.path.splitext(filename)[0], filename, framerate, width, height, duration)
            return videodata

#conversionInfo:
#   
#   0: TileSize
#   1: Tiles
#   2: Bins
#   3: Gamma
def calcAscii(imageArr, conversionInfo):
    #We need to calcualate the percieved brightness of each pixel
    #Then assign them to a bin
    #And a character
    pbr = (3 * imageArr[..., 0] + 10 * imageArr[..., 1] + imageArr[..., 2]) / 14   # perceived brightness, 0-253 so that the brightest character gets shown
    #pbr normalised to 0 to 1
    #also add gamma
    normal = (pbr / 253.0) ** conversionInfo[3]
    idx = np.digitize(normal, conversionInfo[2])-1
    asciimage = conversionInfo[1][idx].transpose(0,2,1,3).reshape(idx.shape[0]*conversionInfo[0], idx.shape[1]*conversionInfo[0])
    return asciimage


def showimage(result, conversionInfo, startStartTime, totalFrames, nextFrameTime, photoimage:ImageTk.PhotoImage):
    startTime = time.perf_counter()
    try:
        inputimage = Image.frombytes("RGB", size, result.stdout.read(size[0] * size[1] * 3))
    except ValueError as e:
        print(e)
        return
    finalascii = calcAscii(np.asarray(inputimage, dtype=np.uint32),conversionInfo)
    photoimage.paste(Image.fromarray(finalascii, "L"))
    label1.image = photoimage #type:ignore
    label1["image"] = photoimage
    
    totalTime = datetime.now() - startStartTime
    totalFrames +=1
    asciiTime = 0
    if totalTime.seconds != 0 and totalFrames != 0:
        endTime = time.perf_counter()
        asciiTime = (endTime-startTime)
        # print(f"Frames: {totalFrames}")
        # print(f"Elapsed: {totalTime.total_seconds()}")
        # print(f"fps: {str(totalFrames / totalTime.total_seconds())}")
        # print(f"Time To Wait: {timetowait}")
        
        label2.text = f"fps: {str(round(totalFrames / totalTime.total_seconds(), 2))}" #type:ignore
        label2["text"] = f"fps: {str(round(totalFrames / totalTime.total_seconds(), 2))}"

    label3.text = f"Ascii Conversion Time (Millisconds): {round(asciiTime*1000, 2)} / {round(videodata.mFrameTime), 2}" #type:ignore
    label3["text"] = f"Ascii Conversion Time (Millisconds): {round(asciiTime*1000, 2)} / {round((videodata.mFrameTime), 2)}"
    label4.text = f"Frame: {totalFrames}" #type:ignore
    label4["text"] = f"Frame: {totalFrames}"
    label5.text = f"Elapsed Time: {timedelta(seconds=int(round(totalTime.total_seconds(), 2)))} / {timedelta(seconds=int(round(videodata.mDuration, 2)))}" #type:ignore
    label5["text"] = f"Elapsed Time: {timedelta(seconds=int(round(totalTime.total_seconds(), 2)))} / {timedelta(seconds=int(round(videodata.mDuration, 2)))}"
   
   
    nextFrameTime += videodata.mFrameTime / 1000
    delay = max(1, int((nextFrameTime - time.perf_counter()) * 1000))
    root.after(delay, lambda:showimage(result, conversionInfo, startStartTime, totalFrames, nextFrameTime, photoimage))

# def torgb(hex):
#     if type(hex) == "tuple":
#         return hex
#     return tuple(int(hex[i:i+2], 16) for i in (0, 2, 4))
def createAsciiTiles(asciiPallete, tileSize, font):
    # a list of hex or rgb
    #colourPallete = [torgb("")]
    asciiTiles = np.zeros((len(asciiPallete), tileSize, tileSize), dtype=np.uint8)
    asciiArray = np.array(asciiPallete)
    for i, char in enumerate(asciiArray):
        #create a tile write the character to it and save it into the tiles array
        tileImage = Image.new("L", (tileSize, tileSize), 0)
        tileDraw = ImageDraw.Draw(tileImage)
        tileDraw.text((tileSize/2, tileSize/2), char, fill=255, font=font, anchor="mm")
        tileArray = np.asarray(tileImage)
        asciiTiles[i] = tileArray
    bins = np.linspace(0,1,len(asciiTiles))
    return bins, asciiTiles





#--------- initialisation ----------
#Generate Tiles
#Darker -> Brighter
pallete1 = r"█▇▆▅▄▃▂▁"
pallete2 = r"@%#*+=-:."
pallete3 = r"█▓▒░"
pallete4 = r"#*:."
pallete5 = r"─│┼╋╂╀╁"
pallete6 = r"10"
pallete7 = r"◼◾▪▫▢▢▢"
pallete8 = r"╫╪╬║═│─"
pallete9 = r"ASCIIART"
pallete10 =  r"•·∙."
pallete11 = r"@%persona#*+=-:."
asciiPallete = list(pallete2)
asciiPallete.reverse()
#asciiPallete.append(" ")

tileSize =8
font = ImageFont.truetype(os.path.join(os.path.dirname(__file__), r"dejavu-sans-mono\ttf\DejaVuSansMono.ttf"))
bins, tiles = createAsciiTiles(asciiPallete, tileSize, font)
filename = os.path.join("input_videos", "input7.mp4")
videodata:VideoData = VideoData.CreateNew(filename) #type:ignore

#------------------ /initialisation ------------------
#----------- Video Streaming & Conversion ------------
#we need to start streaming the video in
#maximum amount of characters along one side
gamma = .75
maxLen = 240
scale = maxLen / max(videodata.mWidth, videodata.mHeight)
size = (max(1, round(videodata.mWidth * scale)), max(1, round(videodata.mHeight * scale)))

maxDisplay = 800
ascii_w, ascii_h = size[0] * tileSize, size[1] * tileSize
displayScale = maxDisplay / max(ascii_w, ascii_h)
displaySize = (round(ascii_w * displayScale), round(ascii_h * displayScale))
print(f"Converting video: {videodata.mFileName}\nWith Framerate: {videodata.mFrameRate}\nUsing Pallete:{asciiPallete}\nWith Gamma: {gamma}\nat:{size}\nto:{displaySize}")
ffmpegProcessCommand = ["ffmpeg", "-i", filename, "-f" , "rawvideo", "-pix_fmt", "rgb24", "-vf",f"scale={size[0]}:{size[1]}:flags=neighbor","pipe:1"]
result = subprocess.Popen(ffmpegProcessCommand, stdout=subprocess.PIPE, stderr = subprocess.DEVNULL)

root = tk.Tk()
root.geometry(f"1600x900")
root.configure(bg="Black")
labelfont = tkfont.Font(root,family="Monocraft")
label2 = tk.Label(root, font=labelfont, bg="black", foreground="white")
label2.pack(anchor='nw')
label4 = tk.Label(root, font=labelfont, bg="black", foreground="white")
label4.pack(anchor='nw')
label5 = tk.Label(root, font=labelfont, bg="black", foreground="white")
label5.pack(anchor='nw')
label3 = tk.Label(root, font=labelfont, bg="black", foreground="white")
label3.pack(anchor='nw')
label1 = tk.Label(root, bg="black")
label1.pack()
totaltime = 0
startStartTime = datetime.now()
totalFrames = 0
conversionInfo = [tileSize, tiles, bins, gamma]
#                                        ^ gamma
#the time calc for the last frame
photoimage = ImageTk.PhotoImage(Image.new("L", (ascii_w, ascii_h), 0))#type:ignore
showimage(result, conversionInfo, startStartTime, totalFrames, time.perf_counter(), photoimage)
root.mainloop()
#---------- /Video Streaming & Conversion ------------