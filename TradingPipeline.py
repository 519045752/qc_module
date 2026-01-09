import json
import threading
from typing import Generator, Any, Callable, Dict, Optional, List

from EnvironmentProvider import EnvironmentProvider
from Log import log, Log
from SignalRegister import SignalRegister
from TradingTrigger import TradingTrigger
from WatchdogRegister import WatchdogRegister


class TradingPipeline:
    _instance = None
    _lock = threading.Lock()
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config):
        if not TradingPipeline._initialized:
            self.pipeline: Dict[str, List[TradingTrigger]] = {}
            self._total_holding_weight: float = 0

            for target in config['targets']:
                for strategy in target['strategies']:
                    trigger = (TradingTrigger.create()
                               .on(target)
                               .when(strategy)
                               # .log()
                               )
                    self.add(trigger)

            TradingPipeline._initialized = True

    def add(self, trigger: TradingTrigger):
        target_name = trigger.target.name

        if target_name not in self.pipeline:
            self.pipeline[target_name] = []
        # 检查是否已存在相同策略的触发器
        # existing_strategies = [t.strategy.name for t in self.pipeline[target_name] if t.strategy]
        # if trigger.strategy and trigger.strategy.name in existing_strategies:
        #     pass
        self.pipeline[target_name].append(trigger)
        #TODO 按照标的的priority排序
        self.pipeline[target_name] = sorted(self.pipeline[target_name], key=lambda x: x.strategy.priority)
        self._reassign_attributes()
        return self

    def log(self):
        for target_name in self.pipeline:
            log.error(target_name)
            for trigger in self.pipeline[target_name]:
                log.debug(trigger)
        return self

    def _reassign_attributes(self):
        total_holding_weight = 0
        for target_name in self.pipeline:
            total_holding_weight += self.pipeline[target_name][0].target.holding_weight

        for target_name in self.pipeline:
            for trigger in self.pipeline[target_name]:
                trigger.target.holding_percentage = trigger.target.holding_weight/total_holding_weight

        return self

    def sort(self):
        for target_name in self.pipeline:
            self.pipeline[target_name] = sorted(self.pipeline[target_name], key=lambda x: x.strategy.priority)
        return self

    def execute(self):
        # FIXME 线程堵塞情况下, 单例导致env相互覆盖, 考虑加锁
        envProvider = EnvironmentProvider.get_instance()
        watchdog_func = WatchdogRegister()
        for watchdog in envProvider.env.watchdog_list:
            if watchdog_func(watchdog):
                log.error(f"触发看门狗{watchdog}!")
                return

        signal_func = SignalRegister()

        for target_name in self.pipeline:
            for trigger in self.pipeline[target_name]:
                # pass
                if signal_func(trigger.strategy.name, trigger):
                    # TODO 风控, 但是针对的是标的 还是 标的的策略?
                    # TODO 交易语句
                    log.error("执行交易!")


        return self