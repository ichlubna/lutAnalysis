# Prerequisities
# git clone -b stable --recursive https://github.com/mitsuba-renderer/mitsuba3
# cd mitsuba3; mkdir build; cd build
# cmake .. -G Ninja -DMI_ENABLE_EMBREE=0
# In mitsuba.config use these variants: "enabled": ["scalar_rgb", "scalar_rgb_double", "llvm_ad_rgb"],
# ninja
# source setpath.sh

import mitsuba as mi
import numpy as np
import os
from pathlib import Path
import tifffile

# Scenes downloaded from https://benedikt-bitterli.me/resources/
# and extracted in the directory
sceneFilesDirectory = "./scenes"
resultDirectory = "./output"
scenes =[
            {"filename" : "staircase/scene_v3.xml", "cameraStart" : [0.0, 0.0, 0.0], "cameraEnd" : [0.0, 0.0, 5.0]},
            {"filename" : "living-room/scene_v3.xml", "cameraStart" : [0.4, 0.0, 0.0], "cameraEnd" : [-1.0, 0.0, 0.0]},
            {"filename" : "car/scene_v3.xml", "cameraStart" : [1.0, 0.0, 0.0], "cameraEnd" : [-1.0, 0.0, 0.0]},
            {"filename" : "staircase/scene_v3.xml", "cameraStart" : [0.0, 0.0, 0.0], "cameraEnd" : [0.0, 0.0, 5.0]},
            {"filename" : "house/scene_v3.xml", "cameraStart" : [0.0, -0.5, 10.0], "cameraEnd" : [0.0, 2.0, 10.0]},
            {"filename" : "bathroom/scene_v3.xml", "cameraStart" : [0.0, 0.0, 1.5], "cameraEnd" : [0.0, 0.0, 0.0]}
            ]
        
frames = 60
skip = 0
oneFrame = False

mi.set_variant('scalar_rgb_double')

for scene in scenes:
    sceneObj = mi.load_file(os.path.join(sceneFilesDirectory, scene["filename"]), resx=640, resy=480, spp=4096)
    #sceneObj = mi.load_file(os.path.join(sceneFilesDirectory, scene["filename"]), resx=7680, resy=4320, spp=4096)
    step = [0.0, 0.0, 0.0]
    for i in range(3):
        cameraRange = scene["cameraEnd"][i] - scene["cameraStart"][i]
        step[i] = cameraRange / (frames-1)
    camera = sceneObj.sensors()[0]
    camera.m_to_world = camera.m_to_world.translate(scene["cameraStart"])
    output = os.path.join(resultDirectory, Path(scene["filename"]).parts[0])
    if not os.path.exists(output):
        os.makedirs(output)

    for frame in range(frames):
        if frame < skip:
            continue
        img = mi.render(sceneObj)
        camera.m_to_world = camera.m_to_world.translate(step)
        np_img = np.array(img, copy=False)
        filename = "{:04d}".format(frame) + ".tiff"
        tifffile.imwrite(os.path.join(output, filename), np_img, dtype=np.float64, photometric='rgb')
        print("Rendered view "+str(frame+1)+" of "+str(frames))
        if oneFrame:
            print("Terminated early")
            break

