# -*- coding: utf-8 -*-
"""
Spyder Editor

This is a temporary script file.
"""

import os, glob, shutil
from PIL import Image, ImageSequence

# Scan subfolders
dir_sub = sorted(next(os.walk('.'))[1])
print("=====================================================")
print("Subfolers: ",dir_sub)
dir_root = os.getcwd()
print("Data root path: ", dir_root)
print("=====================================================",'\n\n\n')

for d in dir_sub:
    dir_subPaths = os.path.join(dir_root,d)
    print("List of sub folders: ", dir_subPaths)
    print("---------------------------------------------------------------------------")
    if os.path.isdir(os.path.join(dir_subPaths,"merged")):
        recordings = sorted([i for i in glob.glob(os.path.join(dir_subPaths,"merged",'*.tif'))])
        print("List of files @" , d ," :")
        print(*recordings,sep="\n")

        for i in recordings:
            filename_origin = os.path.basename(i).split('.')[0]
            im = Image.open(i)
            for j, page in enumerate(ImageSequence.Iterator(im)):
                filename_out = "{}_{}.png".format(os.path.join(dir_root,filename_origin),j+1)
                page.save(filename_out)
                print(filename_out, " coverted!")
