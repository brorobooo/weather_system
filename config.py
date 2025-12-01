# # config.py

import os

class Config:
    DB_HOST = 'localhost'
    DB_USER = 'root'
    DB_PASSWORD = 'root'
    DB_NAME = 'weather_system'
    DB_PORT = 3306
    
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://root:root@localhost/weather_system'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True
    SQLALCHEMY_RECORD_QUERIES = True
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 20,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
        'connect_args': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION'"
        }
    }
    # 安全配置
    CACHE_TYPE = 'SimpleCache'  # 添加缓存配置
    CACHE_DEFAULT_TIMEOUT = 300
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-123')
    # 天气API配置
    QWEATHER_API_HOST = "#"
    QWEATHER_API_KEY = os.getenv("#", "#")

