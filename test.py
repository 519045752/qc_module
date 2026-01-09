import json
from dataclasses import asdict
from datetime import datetime
from AlgorithmImports import *

import yaml
from EnvironmentProvider import EnvironmentProvider
from TradingPipeline import TradingPipeline



if __name__ == '__main__':

    with open('./config.yaml', 'r', encoding='utf-8') as file:
        config = yaml.safe_load(file)

    envProvider = EnvironmentProvider(config)
    envProvider.log()

    pipeline = TradingPipeline(config)
    pipeline.execute()
