import os
import logging
import time
from logging.handlers import TimedRotatingFileHandler
from app.utils.tools import get_root_path

def init_log(log_name='default'):
    log_name = '{}.log'.format(log_name)
    log_dir = os.path.join(get_root_path(), 'log')
    log_path = os.path.join(log_dir, log_name)

    if not os.path.exists(log_dir):
        os.mkdir(log_dir)

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    handler = TimedRotatingFileHandler(
        filename=log_path, when='MIDNIGHT', interval=1, backupCount=30)
    fmt = "[%(asctime)s] [%(process)d] [%(levelname)s] - %(module)s.%(funcName)s (%(filename)s:%(lineno)d) - %(message)s"
    handler.setFormatter(logging.Formatter(fmt))
    handler.suffix = "%Y-%m-%d.log"
    logger.addHandler(handler)
    handlers = [handler]
    logging.root.handlers = handlers

if __name__ == '__main__':
    pass
    # init_log(log_name='test')
    # logging.info('test')
    # logging.warning('warning')
    # logging.error('error')
    # for log in read_log():
    #     print(log)