# -*- coding: utf-8 -*-
import os
import sys
import yaml
from instruments import Meteostation
from general.functions import logger, maintenance, files_in_directory
from functions import copy_files

log = logger("scripts/logs/buchillon")
log.initialise("Processing Buchillon data")

log.begin_stage("Collecting inputs")
with open("scripts/input_python.yaml", "r") as f:
    directories = yaml.load(f, Loader=yaml.FullLoader)

for directory in directories.values():
    if not os.path.exists(directory):
        os.makedirs(directory)

if len(sys.argv) == 1:
    files = files_in_directory(directories["Level0"])
    files.sort()
    log.info("Reprocessing complete dataset from {}".format(directories["Level0"]))
elif len(sys.argv) == 2:
    files = copy_files(directories["Level0"], directories["Raw"])
    log.info("Live processing {} files.".format(len(files)))
else:
    raise ValueError("Incorrect arguments provided.")
log.end_stage()

log.begin_stage("Processing data to L1")
sensor = Meteostation(log=log)
for file in files:
    if "_WeatherSensor_" in file:
        if sensor.read_data(file):
            sensor.quality_assurance(file_path="notes/quality_assurance.json")
            sensor.export(directories["Level1"], "L1_Buchillon")
log.end_stage()


