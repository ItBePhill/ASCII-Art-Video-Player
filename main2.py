from ffmpeg import probe
import ffmpeg.errors
from fractions import Fraction
import numpy as np
import os
import shutil
import subprocess
import tkinter as tk
from PIL import Image, ImageTk, ImageDraw, ImageFont
from alive_progress import alive_bar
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
            framerate = float(Fraction(int(videoprobe["streams"][0]["avg_frame_rate"].split("/")[0])))
            width = int(videoprobe["streams"][0]["width"])
            height = int(videoprobe["streams"][0]["height"])
            videodata = VideoData(os.path.splitext(filename)[0], filename, maxframes, framerate, width, height)
            return videodata









#--------- initialisation ----------
#Generate Tiles
asciiPallete = [".", "*", "+", "@"]
asciiArray = np.array(asciiPallete)
tileSize = 8
font = ImageFont.load_default(tileSize)
asciiTiles = np.zeros((len(asciiPallete), tileSize, tileSize))
for i, char in enumerate(asciiArray):
    #create a tile write the character to it and save it into the tiles array
    tileImage = Image.new("L", (tileSize, tileSize), 0)
    tileDraw = ImageDraw.Draw(tileImage)
    tileDraw.text((tileSize/2, tileSize/2), char, fill=255, font=font, anchor="mm")
    tileArray = np.asarray(tileImage)
    asciiTiles[i] = tileArray
bins = np.linspace(0,1,len(asciiTiles))


filename = "input4.mp4"
videodata = VideoData.CreateNew(filename)
print(videodata.mName)
print(videodata.mFrameRate)
print(videodata.mFrameTime)
print(videodata.mMaxFrames)
print(f"{videodata.mWidth}x{videodata.mHeight}")
print(videodata.mFileName)

#we need to start streaming the video in
ffmpegProcessCommand = ["ffmpeg", "-i", filename, "-f" , "rawvideo", "-pix_fmt", "rgb24", "-vf","scale=iw*0.125:ih*0.125:flags=neighbor" ,"pipe:1"]
result = subprocess.Popen(ffmpegProcessCommand, stdout=subprocess.PIPE, stderr = subprocess.DEVNULL)
sizeMult = 8
root = tk.Tk()
root.geometry(f"1920x1080")
label1 = tk.Label(root)
label1.pack()
with alive_bar(total = int(videodata.mMaxFrames)) as bar:
    def showimage(result):
        try:
            image = ImageTk.PhotoImage(Image.frombytes("RGB", ( int(videodata.mWidth/sizeMult), int(videodata.mHeight/sizeMult) ), result.stdout.read(int(videodata.mWidth/sizeMult)*int(videodata.mHeight/sizeMult)*3)).resize((int(videodata.mWidth), int(videodata.mHeight))))
        except ValueError as e:
            print(e)
            return
        label1.image = image
        label1["image"] = image
        root.after(int(videodata.mFrameTime* 1000) , lambda:showimage(result))
        bar()

showimage(result)
root.mainloop()