# -*- coding: utf-8 -*-
import json
import numpy as np
from envass import qualityassurance
from datetime import datetime
import math
import os
from shutil import copyfile


def copy_files(out_folder, in_folder):
    copied = []
    for root, _, files in os.walk(in_folder):
        for file in files:
            file_path = os.path.join(root, file)
            if os.path.isfile(file_path):
                file_list.append(file_path)
    for file in file_list:
        if ".dat" in file and "Buchillon_" in file and len(file.split("_")) > 3:
            copyfile(os.path.join(in_folder, file), os.path.join(out_folder, file))
            copied.append(os.path.join(out_folder, file))
    return copied

