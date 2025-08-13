import os
import sys

# 添加当前目录和app目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
app_dir = os.path.join(current_dir, 'app')
sys.path.append(app_dir)

# 导入application.py中的create_app函数
from application import create_app

# 导入模型
from app.models.user import User
from app.models.device import Device
from app.models import db
from werkzeug.security import generate_password_hash

# 创建应用实例
app = create_app()

# 确保在应用上下文中执行
with app.app_context():
    # 创建所有数据库表
    db.create_all()

    # 检查是否已有管理员用户
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        # 创建管理员用户
        admin = User(username='admin',
                     email='admin@example.com',
                     password='admin123',
                     is_admin=True)
        db.session.add(admin)
        db.session.commit()
        print('管理员用户已创建: 邮箱=admin@example.com, 密码=admin123')
    else:
        print('管理员用户已存在')

    # 添加一些示例设备
    if not Device.query.first():
        devices = [
            Device(device_code='JETSON001', device_name='Jetson Nano 开发板', device_type='AI 开发板'),
            Device(device_code='JETSON002', device_name='Jetson Xavier NX', device_type='AI 开发板'),
            Device(device_code='RPI001', device_name='Raspberry Pi 4', device_type='单板计算机')
        ]
        db.session.add_all(devices)
        db.session.commit()
        print('已添加示例设备数据')
    else:
        print('设备数据已存在')

print('数据库初始化完成')