# # # app/extensions.py
# # from flask_sqlalchemy import SQLAlchemy
# # from flask_login import LoginManager
# # from flask_caching import Cache
# # from datetime import datetime, timedelta
# # import pickle
# # import os
# #
# # # 创建核心扩展实例
# # db = SQLAlchemy()
# # login_manager = LoginManager()
# # flask_cache = Cache(config={'CACHE_TYPE': 'SimpleCache'})
# #
# #
# # class HybridCache:
# #     """混合缓存系统（兼容新旧版本）"""
# #
# #     def __init__(self):
# #         self.file_cache = FileCache()
# #         self.flask_cache = flask_cache
# #
# #     def save(self, key, data, timeout=None):
# #         """保存数据到双缓存"""
# #         # 文件缓存（兼容旧系统）
# #         self.file_cache.save(key, data)
# #         # Flask-Caching（新系统）
# #         self.flask_cache.set(key, data, timeout=timeout)
# #
# #     def load(self, key):
# #         """优先从Flask-Caching加载"""
# #         # 尝试新缓存
# #         data = self.flask_cache.get(key)
# #         if not data:
# #             # 回退到文件缓存
# #             data = self.file_cache.load(key)
# #             if data:
# #                 # 回填到新缓存
# #                 self.flask_cache.set(key, data)
# #         return data
# #
# #
# # class FileCache:
# #     """原有文件缓存实现（保持兼容）"""
# #
# #     def __init__(self, cache_dir='data_cache', expiry_hours=6):
# #         self.cache_dir = cache_dir
# #         self.expiry = timedelta(hours=expiry_hours)
# #         os.makedirs(cache_dir, exist_ok=True)
# #
# #     def _get_cache_path(self, key):
# #         return os.path.join(self.cache_dir, f"{key}.pkl")
# #
# #     def save(self, key, data):
# #         with open(self._get_cache_path(key), 'wb') as f:
# #             pickle.dump({
# #                 'timestamp': datetime.now(),
# #                 'data': data
# #             }, f)
# #
# #     def load(self, key):
# #         path = self._get_cache_path(key)
# #         if os.path.exists(path):
# #             with open(path, 'rb') as f:
# #                 cache = pickle.load(f)
# #                 if datetime.now() - cache['timestamp'] < self.expiry:
# #                     return cache['data']
# #         return None
# #
# #
# # # 初始化混合缓存
# # cache = HybridCache()
# #
# #
# # # 用户加载器（保持原有）
# # @login_manager.user_loader
# # def load_user(user_id):
# #     from app.models import User
# #     return User.query.get(int(user_id))
# #
# #
# # def init_extensions(app):
# #     """统一初始化扩展"""
# #     db.init_app(app)
# #     login_manager.init_app(app)
# #     flask_cache.init_app(app)
# #     login_manager.login_view = 'auth.login'
#
# # from flask_sqlalchemy import SQLAlchemy
# # from flask_login import LoginManager
# # from flask_caching import Cache
# # from datetime import datetime, timedelta
# # import pickle
# # import os
# #
# # # 创建核心扩展实例
# # db = SQLAlchemy()
# # login_manager = LoginManager()
# # flask_cache = Cache()
# #
# # def init_extensions(app):
# #     """统一初始化扩展"""
# #     db.init_app(app)
# #     login_manager.init_app(app)
# #     flask_cache.init_app(app)  # 关键：初始化Flask-Caching
# #     login_manager.login_view = 'auth.login'
# #
# # @login_manager.user_loader
# # def load_user(user_id):
# #     from app.models import User
# #     return User.query.get(int(user_id))
#
# from flask_sqlalchemy import SQLAlchemy
# from flask_login import LoginManager
# from flask_caching import Cache
#
# # 创建核心扩展实例
# db = SQLAlchemy()
# login_manager = LoginManager()
# cache = Cache()  # 标准初始化
#
# # 用户加载器（保持原有）
# @login_manager.user_loader
# def load_user(user_id):
#     from app.models import User
#     return User.query.get(int(user_id))
#
# def init_extensions(app):
#     """统一初始化扩展"""
#     db.init_app(app)
#     login_manager.init_app(app)
#     cache.init_app(app)  # 关键：根据config.py配置初始化
#     login_manager.login_view = 'auth.login'
# from flask_sqlalchemy import SQLAlchemy
# from flask_login import LoginManager
# from flask_caching import Cache
#
# # 创建扩展实例
# db = SQLAlchemy()
# login_manager = LoginManager()
# cache = Cache()  # ✔️ 标准缓存实例名称
#
# def init_extensions(app):
#     db.init_app(app)
#     login_manager.init_app(app)
#     try:
#         cache.init_app(app)
#         print("Cache type after init:", cache.cache.__class__.__name__)  # 修改此处，直接获取缓存类型名称
#     except Exception as e:
#         print(f"Cache initialization failed: {e}")
#     login_manager.login_view = 'auth.login'
#
# @login_manager.user_loader
# def load_user(user_id):
#     from app.models import User
#     return User.query.get(int(user_id))
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_caching import Cache
from flask_migrate import Migrate

# 初始化核心扩展
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
cache = Cache()
migrate = Migrate()


def init_extensions(app):
    """扩展初始化（增加健康检查）"""
    # 数据库初始化
    db.init_app(app)

    # 登录管理
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # 数据库迁移
    migrate.init_app(app, db)

    # 初始化基础数据
    with app.app_context():
        try:
            from app.models import User
            if not User.query.first():
                app.logger.info("初始化管理员账户...")
                admin = User(
                    username="admin",
                    email="admin@weather.com",
                    role="admin"
                )
                admin.set_password("Admin@1234")
                db.session.add(admin)
                db.session.commit()
        except Exception as e:
            app.logger.error(f"初始化数据失败: {str(e)}")


@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return User.query.get(int(user_id))