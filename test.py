from ffmpeg import probe
import pprint


with open("test_output.txt", "w") as f:
    f.write(pprint.pformat(probe("input4.mp4")))