import threading
from AlgorithmImports import *

from Log import log, Log
from Pojo import Env


class EnvironmentProvider:
    _instance = None
    _lock = threading.Lock()
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config, alg: QCAlgorithm):
        if not EnvironmentProvider._initialized:
            self._load_config(config)
            self._setup_qc(alg)
            EnvironmentProvider._initialized = True

    def log(self):
        log.debug(self.env)
        return self

    def getEnv(self):
        return self.env

    def _load_config(self, config):
        env = Env()
        test_config = config['environment']['backtest']
        env.start_date = test_config['start_date']
        env.cash = f"{test_config['cash']:_}"
        env.order_fee = test_config['order_fee']
        env.currency = test_config['currency']
        env.daily_limit_ratio = test_config['daily_limit_ratio']

        self.env = env
        return env

    def _setup_qc(self, alg):
        alg.set_start_date(self.env.start_date.year, self.env.start_date.month, self.env.start_date.day)  # 设置回测起始日期
        alg.set_cash(self.env.cash)  # 设置初始资金
        alg.set_security_initializer(lambda security: security.set_fee_model(
            ConstantFeeModel(self.env.order_fee, self.env.currency)))
