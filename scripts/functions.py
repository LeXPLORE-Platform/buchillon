# -*- coding: utf-8 -*-
import os
import copy
import json
import ftplib
import netCDF4
import numpy as np
import pandas as pd
from shutil import move
from scipy.interpolate import griddata
from datetime import datetime, timedelta
from math import sin, cos, sqrt, atan2, radians
from dateutil.relativedelta import relativedelta
from envass import qualityassurance
from general.functions import logger


def retrieve_new_files(folder, creds, server_location="data", filetype=".csv", remove=False, overwrite=False, log=logger()):
    files = []
    log.info("Connecting to {}.".format(creds["ftp"]), indent=1)
    ftp = ftplib.FTP(creds["ftp"], timeout=100)
    ftp.login(creds["user"], creds["password"])
    server_files = ftp.nlst(server_location)
    local_files = os.listdir(folder)
    for file in server_files:
        file_name = os.path.basename(file)
        if file.endswith(filetype) and (overwrite or file_name not in local_files):
            log.info("Downloading file {}".format(file), indent=2)
            download_file(file, os.path.join(folder, file_name), ftp)
            if remove:
                ftp.delete(file)
            files.append(os.path.join(folder, file_name))
    files.sort()
    return files


def download_file(server, local, ftp):
    with open(local, "wb") as f:
        ftp.retrbinary("RETR " + server, f.write)


def merge_files(output_folder, new_files):
    files = []
    for file in new_files:
        try:
            file_name = os.path.basename(file)
            day_name = "Buchillon_WeatherSensor_" + file_name[24:34] + ".dat"
            day_file = os.path.join(output_folder, day_name)
            if os.path.isfile(day_file):
                df1 = pd.read_csv(day_file, header=None)
                df2 = pd.read_csv(file, header=None)
                df = pd.concat([df1, df2], ignore_index=True)
                df = df.drop_duplicates(subset=df.columns[0], keep='last')
                df = df.sort_values(by=df.columns[0])
                df.to_csv(day_file, index=False, header=False)
                os.remove(file)
            else:
                os.rename(file, day_file)
            if day_file not in files:
                files.append(day_file)
        except:
            print("Failed to merge: {}".format(file))
    files.sort()
    return files

