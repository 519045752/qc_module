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

    # def __init__(self, config, alg: QCAlgorithm):
    def __init__(self, config):
        if not EnvironmentProvider._initialized:
            self.config = config
            self.env = Env()
            self.equity = {}
            self.index = {}
            self._load_config(config)
            # self._setup_qc()
            EnvironmentProvider._initialized = True

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            raise Exception("EnvironmentProvider尚未初始化, 调用构造函数先.")
        return cls._instance

    def log(self):
        log.debug(self.env)
        return self


    def _load_config(self, config):
        test_config = config['environment']['backtest']
        self.env.start_date = test_config['start_date']
        self.env.cash = test_config['cash']
        self.env.order_fee = test_config['order_fee']
        self.env.currency = test_config['currency']
        self.env.daily_limit_ratio = test_config['daily_limit_ratio']
        self.env.watchdog_list = config['environment']['watchdog_list']

    def _setup_qc(self, alg):
    # def _setup_qc(self):
        alg.set_start_date(self.env.start_date.year, self.env.start_date.month, self.env.start_date.day)  # 设置回测起始日期
        alg.set_cash(self.env.cash)  # 设置初始资金
        alg.set_security_initializer(lambda security: security.set_fee_model(
            ConstantFeeModel(self.env.order_fee, self.env.currency)))
        self.equity["SPY"] = alg.add_equity("SPY", Resolution.MINUTE)
        self.index["VIX"] = alg.add_index("VIX", Resolution.MINUTE)

        for target in self.config["targets"]:
            self.equity[target["name"]] = target


