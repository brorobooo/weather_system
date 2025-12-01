import requests
import json
from datetime import datetime
from flask import current_app
import logging
import sys
import os

# 添加spider目录到系统路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from spider.map import get_province_weather_from_db

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 和风天气API密钥
HEFENG_API_KEY = "d57ec68b5ff245e785ebb14e164c7aa5"

def get_city_weather(location):
    """
    获取城市实时天气数据

    Args:
        location: 城市ID或经纬度坐标

    Returns:
        包含天气数据的字典，获取失败则返回None
    """
    try:
        # 实时天气API
        url = f"https://devapi.qweather.com/v7/weather/now"

        params = {
            "location": location,
            "key": HEFENG_API_KEY,
            "lang": "zh",
            "unit": "m"  # 公制单位
        }

        print(f"\n请求和风天气API: {url} 参数: {params}")
        response = requests.get(url, params=params)
        data = response.json()
        print(f"和风天气API响应: {data}")

        if data.get("code") == "200":
            logger.info(f"成功获取城市 {location} 的天气数据")
            return data["now"]
        else:
            error_msg = f"获取天气数据失败，错误码: {data.get('code')}, 错误信息: {data}"
            logger.error(error_msg)
            print(error_msg)
            return None

    except Exception as e:
        error_msg = f"获取天气数据时发生错误: {str(e)}"
        logger.error(error_msg)
        print(error_msg)
        return None

def get_province_weather():
    """
    获取中国各省份的天气数据

    Returns:
        包含各省份天气数据的字典
    """
    # 主要省会城市ID
    province_cities = {
        "北京": "101010100",
        "天津": "101030100",
        "上海": "101020100",
        "重庆": "101040100",
        "河北": "101090101",  # 石家庄
        "山西": "101100101",  # 太原
        "辽宁": "101070101",  # 沈阳
        "吉林": "101060101",  # 长春
        "黑龙江": "101050101",  # 哈尔滨
        "江苏": "101190101",  # 南京
        "浙江": "101210101",  # 杭州
        "安徽": "101220101",  # 合肥
        "福建": "101230101",  # 福州
        "江西": "101240101",  # 南昌
        "山东": "101120101",  # 济南
        "河南": "101180101",  # 郑州
        "湖北": "101200101",  # 武汉
        "湖南": "101250101",  # 长沙
        "广东": "101280101",  # 广州
        "广西": "101300101",  # 南宁
        "海南": "101310101",  # 海口
        "四川": "101270101",  # 成都
        "贵州": "101260101",  # 贵阳
        "云南": "101290101",  # 昆明
        "西藏": "101140101",  # 拉萨
        "陕西": "101110101",  # 西安
        "甘肃": "101160101",  # 兰州
        "青海": "101150101",  # 西宁
        "宁夏": "101170101",  # 银川
        "新疆": "101130101",  # 乌鲁木齐
        "内蒙古": "101080101",  # 呼和浩特
        "香港": "101320101",
        "澳门": "101330101",
        "台湾": "101340101"  # 台北
    }

    province_weather = {}

    # 测试北京的天气数据，确保API正常工作
    test_data = get_city_weather("101010100")
    print(f"\n测试北京天气数据: {test_data}")

    for province, city_id in province_cities.items():
        try:
            weather_data = get_city_weather(city_id)
            if weather_data and 'temp' in weather_data:
                # 提取需要的数据
                try:
                    temp = float(weather_data["temp"])
                    humidity = float(weather_data["humidity"])
                    wind_scale = float(weather_data["windScale"])
                    vis = float(weather_data["vis"])

                    province_weather[province] = {
                        "温度": temp,
                        "湿度": humidity,
                        "风力": wind_scale,
                        "能见度": vis
                    }
                    print(f"{province}: 温度={temp}°C (类型: {type(temp)})")
                except (ValueError, TypeError) as e:
                    print(f"转换{province}数据时出错: {str(e)}")
                    province_weather[province] = {
                        "温度": 25.0,
                        "湿度": 50.0,
                        "风力": 3.0,
                        "能见度": 10.0
                    }
                # 已经在上面打印了温度信息，这里不需要重复打印
            else:
                # 如果获取失败，使用默认值
                province_weather[province] = {
                    "温度": 25.0,
                    "湿度": 50.0,
                    "风力": 3.0,
                    "能见度": 10.0
                }
                print(f"使用默认天气数据代替 {province} 的实时数据")
        except Exception as e:
            # 如果发生异常，使用默认值
            province_weather[province] = {
                "温度": 25.0,
                "湿度": 50.0,
                "风力": 3.0,
                "能见度": 10.0
            }
            print(f"获取 {province} 天气数据时发生错误: {str(e)}")

    print(f"\n最终获取到 {len(province_weather)} 个省份的天气数据")
    return province_weather
