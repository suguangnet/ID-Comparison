# 配置文件
import os

class Config:
    # API配置信息（使用您提供的信息）
    APP_CODE = '995d64edfb414b699ba5e27720d03bAB'
    
    # API接口地址
    # 这是阿里云市场身份证实名认证API的地址
    API_BASE_URL = os.environ.get('API_BASE_URL', 'https://idenauthen.market.alicloudapi.com')
    
    # 调试模式
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # 其他配置
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-here')