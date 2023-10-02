# -*- coding: utf-8 -*-
import os
import math
import json
import warnings
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.interpolate import griddata
from datetime import datetime, timedelta, timezone
from general.functions import GenericInstrument, json_converter


class Meteostation(GenericInstrument):
    def __init__(self, *args, **kwargs):
        super(Meteostation, self).__init__(*args, **kwargs)
        self.general_attributes = {
            "institution": "EPFL",
            "source": "Buchillon Field Station",
            "references": "Buchillon Field Station",
            "history": "See history on Renku",
            "conventions": "CF 1.7",
            "comment": "Data from the Meteostation on Buchillon Field Station in Lake Geneva",
            "title": "Buchillon Field Station"
        }

        self.dimensions = {
            'time': {'dim_name': 'time', 'dim_size': None}
        }

        self.variables = {
            'time': {'var_name': 'time', 'dim': ('time',), 'unit': 'seconds since 1970-01-01 00:00:00',
                     'long_name': 'time'},
            'wt35': {'var_name': 'wt35', 'dim': ('time',), 'unit': 'degC', 'long_name': 'Water Temperature at 35m'},
            'wt1': {'var_name': 'wt1', 'dim': ('time',), 'unit': 'degC', 'long_name': 'Water Temperature at 1m'},
            'at10': {'var_name': 'at10', 'dim': ('time',), 'unit': 'degC', 'long_name': 'Air Temperature at 10m'},
            'at7': {'var_name': 'at7', 'dim': ('time',), 'unit': 'degC', 'long_name': 'Air Temperature at 7m'},
            'sw': {'var_name': 'sw', 'dim': ('time',), 'unit': 'W/m^2', 'long_name': 'Solar Radiation'},
            'sw_t': {'var_name': 'sw_t', 'dim': ('time',), 'unit': 'Wh/m^2', 'long_name': 'Solar Radiation Total'},
            'rain': {'var_name': 'rain', 'dim': ('time',), 'unit': 'mm', 'long_name': 'Rainfall'},
            'rh': {'var_name': 'rh', 'dim': ('time',), 'unit': '%', 'long_name': 'Relative Humidity'},
            'dew_p': {'var_name': 'dew_p', 'dim': ('time',), 'unit': 'Deg C', 'long_name': 'Dew Point'},
            'wind_speed_max': {'var_name': 'wind_speed_max', 'dim': ('time',), 'unit': 'm/s',
                               'long_name': 'Gusting Wind Speed'},
            'wind_speed': {'var_name': 'wind_speed', 'dim': ('time',), 'unit': 'm/s', 'long_name': 'Wind Speed'},
            'wind_dir': {'var_name': 'wind_dir', 'dim': ('time',), 'unit': 'Deg', 'long_name': 'Wind Direction'},
        }

    def read_data(self, file):
        self.log.info("Reading data from {}".format(file), 1)
        try:
            with open(file, mode='r') as f:
                first_cell = f.readline().strip().split(',')[0]
            if first_cell == "TOA5":
                df = pd.read_csv(file, header=None)
            else:
                df = pd.read_csv(file, skiprows=4, header=None)
            df.columns = ["time", "RECORD", "wt35", "wt1", "at10", "sw", "sw_t", "rain", "at7", "rh", "dew_p",
                          "wind_max", "Gust_TMx", "wind_speed", "wind_dir"]
            df["time"] = df["time"].apply(lambda x: datetime.timestamp(datetime.strptime(x, '%Y-%m-%d %H:%M:%S')))
            df = df.sort_values(by=['time'])
            empty = np.empty((len(df)))
            empty[:] = np.nan
            for variable in self.variables:
                if variable in df.columns:
                    self.data[variable] = np.array(df[variable].values)
                else:
                    self.data[variable] = empty.copy()
        except Exception as e:
            self.log.info("Failed to read data from {}".format(file), indent=1)
            raise e
        return True
