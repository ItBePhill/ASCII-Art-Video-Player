from PIL import Image, ImageDraw, ImageFont
import tempfile
import os
from ffmpeg.ffmpeg import FFmpeg
from ffmpeg import progress
from ffmpeg import probe
import sys
import shutil
import matplotlib.pyplot as plt
from alive_progress import alive_bar
#TODO:
#   - Use numpy array instead of using getpixel should be a big performance boost!


sys.path.append(r"C:\ProgramData\chocolatey\lib\ffmpeg\tools\ffmpeg\bin")
input_video =  os.path.join(os.path.dirname(__file__), "input2.mp4")
# First we need to take a video and turn it into images
# we will use ffmpeg for this and save the images to a temp folder
maxframes = probe(input_video)["streams"][0]["nb_frames"]

asciis = ["=","+"]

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
        vf="scale=64:-1:flags=neighbor",
    )
)
with alive_bar(total = int(maxframes), manual=True) as bar:
    bar.title = "Extracting Frames"
    @ffmpeg.on("progress")
    def progression(progress):
        #print(f"{progress.frame} / {maxframes}")
        bar(progress.frame / int(maxframes)) 
    ffmpeg.execute()
#print(os.listdir(input_frames))
#next for each pixel of each frame in the folder we check it's brightness and assign it a letter
plt.ion()
plt.show()
with alive_bar(total=len(os.listdir(input_frames))) as bar:
    bar.title = "Converting to Ascii"
    for frame in os.listdir(input_frames):
        frame = os.path.join(input_frames, frame)
        img =  Image.open(frame)
        newimg = Image.new("RGBA", size=(img.width*8,img.height*8), color=(0,0,0))
        d1 = ImageDraw.Draw(newimg)
        for x in range(img.width):
            for y in range(img.height):
                colour = img.getpixel((x,y))
                asciichar = ""
                Y = (3*colour[0] + 10*colour[1] + colour[2]) // 14
                if(Y > (253/2)):
                    asciichar = "+"
                else:
                    asciichar = "-"
                #print(f"Brightness: {Y} | Ascii Char: {asciichar}")
                d1.text((x*8,y*8), asciichar)
        #newimg.save(os.path.join(output_frames, os.path.splitext(os.path.basename(frame))[0]+"_ascii.png"))
        plt.imshow(newimg)
        plt.draw()
        #hate this so much but this is seemingly the only way to do this for some reason
        plt.pause(0.000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001)
    
        bar()

    
        