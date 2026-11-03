from ffmpeg import probe
import ffmpeg.errors
from fractions import Fraction
import numpy as np
import os
import shutil
import subprocess
import tkinter as tk
from tkinter.font import nametofont
from PIL import Image, ImageTk, ImageDraw, ImageFont
from alive_progress import alive_bar
import datetime
class VideoData():
    def __init__(self, name, filename, maxframes, framerate, width, height):
        self.mName = name
        self.mFileName = filename
        self.mMaxFrames = maxframes
        self.mFrameRate = framerate
        self.mFrameTime = framerate / 1000
        self.mWidth = width
        self.mHeight = height
        self.mExtractionFolder = name
        
        if(os.path.exists(self.mExtractionFolder)):
            shutil.rmtree(self.mExtractionFolder)
            os.makedirs(self.mExtractionFolder)
        else:
            os.makedirs(self.mExtractionFolder)
    @staticmethod
    def CreateNew(filename):
        try:
            videoprobe = ffmpeg.probe(filename)
        except ffmpeg.Error as e:
            print(e)
        else:
            maxframes = float(videoprobe["streams"][0]["nb_frames"])
            framerate = float(Fraction(int(videoprobe["streams"][0]["avg_frame_rate"].split("/")[0]), int(videoprobe["streams"][0]["avg_frame_rate"].split("/")[1])))
            width = int(videoprobe["streams"][0]["width"])
            height = int(videoprobe["streams"][0]["height"])
            videodata = VideoData(os.path.splitext(filename)[0], filename, maxframes, framerate, width, height)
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
    normal = (pbr / 255.0) ** conversionInfo[3]
    idx = np.digitize(normal, conversionInfo[2])-1
    asciimage = conversionInfo[1][idx].transpose(0,2,1,3).reshape(idx.shape[0]*conversionInfo[0], idx.shape[1]*conversionInfo[0])
    return asciimage


def showimage(result, conversionInfo, startStartTime, totalFrames):
    try:
        inputimage = Image.frombytes("RGB", size, result.stdout.read(size[0] * size[1] * 3))
    except ValueError as e:
        print(e)
        return
    startTime = datetime.datetime.now()
    finalascii = calcAscii(np.asarray(inputimage, dtype=np.uint32),conversionInfo)
    photoimage = ImageTk.PhotoImage(Image.fromarray(finalascii).resize((720,720)))
    label1.image = photoimage #type:ignore
    label1["image"] = photoimage
    endTime = datetime.datetime.now()
    asciiTime = (endTime-startTime)
    #timetowait = int((videodata.mFrameTime * 1000) - (asciiTime.microseconds / 1000))
    timetowait = 1
    if timetowait < 0:
        timetowait = int(videodata.mFrameTime * 1000)
    #print(timetowait)
    totalTime = datetime.datetime.now() - startStartTime
    totalFrames +=1
    if totalTime.seconds != 0 and totalFrames != 0:
        #print(f"{round(totalFrames / totalTime.seconds, 1)} / {videodata.mFrameRate}")
        label2.text = f"fps: {str(round(totalFrames / totalTime.seconds, 1))}" #type:ignore
        label2["text"] = f"fps: {str(round(totalFrames / totalTime.seconds, 1))}"
    label3.text = f"Ascii Conversion Time: {asciiTime.microseconds / 1000000}" #type:ignore
    label3["text"] = f"Ascii Conversion Time (Seconds): {asciiTime.microseconds / 1000000}"
    root.after(timetowait, lambda:showimage(result, conversionInfo, startStartTime, totalFrames))

def createAsciiTiles(asciiPallete, tileSize, font):
    asciiTiles = np.zeros((len(asciiPallete), tileSize, tileSize))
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
asciiPallete = list(r"$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\|()1{}[]?-_+~<>i!lI;:,^`'")
asciiPallete.reverse()
tileSize = 16
font = ImageFont.truetype(r"C:\Users\Phill\source\repos\video-to-ascii\dejavu-sans-mono\ttf\DejaVuSansMono.ttf")
bins, tiles = createAsciiTiles(asciiPallete, tileSize, font)
filename = "input6.mp4"
videodata:VideoData = VideoData.CreateNew(filename) #type:ignore
#------------------ /initialisation ------------------
#----------- Video Streaming & Conversion ------------
#we need to start streaming the video in
size = (128*2,128)
ffmpegProcessCommand = ["ffmpeg", "-i", filename, "-f" , "rawvideo", "-pix_fmt", "rgb24", "-vf",f"scale={size[0]}:{size[1]}:flags=neighbor" ,"pipe:1"]
result = subprocess.Popen(ffmpegProcessCommand, stdout=subprocess.PIPE, stderr = subprocess.DEVNULL)

sizeMult = 8
root = tk.Tk()
root.geometry(f"1280x720")
label2 = tk.Label(root, font=nametofont("TkTextFont"))
label2.pack(anchor='nw')
label3 = tk.Label(root, font=nametofont("TkTextFont"))
label3.pack(anchor='nw')
label1 = tk.Label(root)
label1.pack()
totaltime = 0
startStartTime = datetime.datetime.now()
totalFrames = 0
conversionInfo = [tileSize, tiles, bins, .75]
#                                        ^ gamma

showimage(result, conversionInfo, startStartTime, totalFrames)
root.mainloop()
#---------- /Video Streaming & Conversion ------------