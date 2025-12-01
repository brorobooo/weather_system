from app import create_app
from app.extensions import db
import sqlalchemy as sa

app = create_app()

with app.app_context():
    # 获取所有表名
    inspector = sa.inspect(db.engine)
    tables = inspector.get_table_names()
    
    print("数据库中的所有表:")
    for table in tables:
        print(f"- {table}")
        
    # 获取每个表的列信息
    for table in tables:
        print(f"\n表 '{table}' 的列信息:")
        columns = inspector.get_columns(table)
        for column in columns:
            print(f"  - {column['name']}: {column['type']}")
