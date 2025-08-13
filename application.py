from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_caching import Cache
from flask_migrate import Migrate
from config import config

# 初始化数据库
db = SQLAlchemy()
# 初始化登录管理器
login_manager = LoginManager()
# 初始化迁移工具
migrate = Migrate()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
# 初始化CSRF保护
csrf = CSRFProtect()

# 初始化缓存
cache = Cache()

# 应用工厂函数
from flask import jsonify

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # 配置缓存
    app.config['CACHE_TYPE'] = 'FileSystemCache'
    app.config['CACHE_DIR'] = 'd:\\Desktop\\sqlite-system-app\\cache'
    app.config['CACHE_THRESHOLD'] = 1000
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    cache.init_app(app)
    migrate.init_app(app, db)

    # 注册蓝图
    from app.routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint)

    from app.routes.records import records as records_blueprint
    app.register_blueprint(records_blueprint)

    from app.routes.marks import marks as marks_blueprint
    app.register_blueprint(marks_blueprint)

    from app.routes.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint)

    # 创建数据库表
    with app.app_context():
        db.create_all()

    # 处理Vite客户端请求
    @app.route('/@vite/client')
    def vite_client():
        return jsonify({})

    return app