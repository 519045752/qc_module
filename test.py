import json
from dataclasses import asdict
from datetime import datetime
from AlgorithmImports import *

import SignalRegister
import yaml

from EnvironmentProvider import EnvironmentProvider
from Log import log
from Pojo import Env
from TradingPipeline import TradingPipeline
from TradingTrigger import TradingTrigger

pipeline = TradingPipeline()

if __name__ == '__main__':

    with open('./config.yaml', 'r', encoding='utf-8') as file:
        config = yaml.safe_load(file)

    envProvider = EnvironmentProvider(config, QCAlgorithm())
    log.debug(envProvider.getEnv())

    for target in config['targets']:
        for strategy in target['strategies']:
            trigger = (TradingTrigger.create()
                       .on(target)
                       .when(strategy)
                       # .log()
                       )
            pipeline.add(trigger)

    env = {
        "vix": 30
    }
