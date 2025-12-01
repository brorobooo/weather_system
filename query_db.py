from app import create_app
from app.models import WeatherData, WeatherHistory

app = create_app()

with app.app_context():
    # 查询 WeatherData 表
    print('WeatherData 表结构:', [column.name for column in WeatherData.__table__.columns])
    print('WeatherData 记录数:', WeatherData.query.count())
    
    # 显示前5条记录
    print('\nWeatherData 前5条记录:')
    for record in WeatherData.query.limit(5).all():
        print(f"城市: {record.城市}, 时间: {record.时间}, 温度: {record.温度}, 天气: {record.天气情况}")
    
    # 查询 WeatherHistory 表
    print('\nWeatherHistory 表结构:', [column.name for column in WeatherHistory.__table__.columns])
    print('WeatherHistory 记录数:', WeatherHistory.query.count())
    
    # 显示前5条记录
    print('\nWeatherHistory 前5条记录:')
    for record in WeatherHistory.query.limit(5).all():
        print(f"城市: {record.城市}, 日期: {record.日期}, 最高温度: {record.最高温度}, 最低温度: {record.最低温度}")
