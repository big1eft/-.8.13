import os
import sys
from flask_migrate import Migrate, init, migrate, upgrade

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

# 导入应用和数据库
from application import create_app, db

# 创建应用实例
app = create_app()

# 初始化迁移
migrate = Migrate(app, db)

# 确保在应用上下文中执行
with app.app_context():
    # 初始化迁移目录
    init()
    # 创建迁移脚本
    migrate(message='Initial migration')
    # 应用迁移
    upgrade()

print('数据库迁移完成')