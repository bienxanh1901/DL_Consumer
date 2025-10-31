"""Logger"""

import logging
import logging.config

from lib.version import service_name


class Logger:
    """
    Initialize and return a logger instance
    """
    LOGGING_CONFIG = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'default': {
                'format': 'time="%(asctime)s" module=%(module)s level=%(levelname)s %(message)s',
            },
        },
        'handlers': {
            'file': {
                'level': 'INFO',
                'class': 'logging.FileHandler',
                'filename': 'all.log',
                'formatter': 'default',
            },
            'stdout': {
                'level': 'INFO',
                'class': 'logging.StreamHandler',
                'formatter': 'default',
            },
        },
        'loggers': {
            service_name(): {
                'handlers': ['file', 'stdout'],
                'level': 'INFO',
                'propagate': True,
            },
        },
    }

    def __init__(self) -> None:
        log_format = ('time="%(asctime)-15s" module=%(module)s '
                      'level=%(levelname)-7s %(message)s')

        logging.config.dictConfig(self.LOGGING_CONFIG)

        self.logger_instance = logging.getLogger(service_name())

    def get_logger(self) -> logging.Logger:
        """
        Get logger instance
        """
        return self.logger_instance


class LoggerMixin:
    """LoggerMixin"""
    def __init__(self) -> None:
        logger = Logger()
        self.log = logger.get_logger()
