# Jetson Nano 测试记录管理系统

这个应用程序是一个基于Flask和SQLite的测试记录管理系统，专为Jetson Nano开发板设计，用于记录和管理硬件测试数据。

## 功能特点

- 用户认证与授权（普通用户和管理员）
- 测试记录的创建、查看、编辑和删除
- 设备管理
- 测试结果统计和数据可视化
- 记录标记功能
- 管理员用户管理
- PDF导出功能
- 响应式设计，适配不同设备
- API接口文档展示（管理员专用）

## 技术栈

- 后端：Python Flask
- 数据库：SQLite
- ORM：SQLAlchemy
- 迁移工具：Flask-Migrate
- 缓存：Flask-Caching
- 前端：HTML, CSS, JavaScript, Bootstrap
- 数据可视化：Chart.js

## 安装说明

### 前提条件
- Python 3.6+ 已安装
- pip 包管理器可用

### 安装步骤

1. 克隆或下载此项目到本地

2. 打开命令行，进入项目目录
   ```
   cd d:\Desktop\sqlite-system-app
   ```

3. 创建虚拟环境（可选但推荐）
   ```
   python -m venv venv
   ```

4. 激活虚拟环境
   - Windows:
     ```
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```
     source venv/bin/activate
     ```

5. 安装依赖包
   ```
   pip install -r requirements.txt
   ```

6. 初始化数据库
   ```
   python init_db.py
   ```
   这将创建数据库文件和初始表结构，并添加一个管理员用户和示例设备数据。

7. 初始化数据库迁移
   ```
   python migrate.py
   ```
   这将创建迁移目录和初始迁移脚本，并应用迁移。

## 运行应用

### 数据库迁移
在对数据模型进行修改后，需要执行以下命令创建和应用迁移：
```
# 创建迁移脚本
python -m flask db migrate -m "描述迁移内容"

# 应用迁移
python -m flask db upgrade
```

### 开发环境
1. 在项目目录中，运行以下命令启动应用
   ```
   python run.py
   ```
   可选环境变量:
   - `FLASK_HOST`: 主机地址 (默认: 0.0.0.0)
   - `FLASK_PORT`: 端口号 (默认: 5000)
   - `FLASK_DEBUG`: 是否启用调试模式 (默认: False)
   - `FLASK_CONFIG`: 配置名称 (默认: default)

2. 打开浏览器，访问 http://localhost:5000

### 生产环境 (Jetson Nano - Ubuntu 18.04)
我们提供了详细的部署指南和自动化脚本，帮助您在Jetson Nano上部署应用。

#### 快速部署指南
1. 请参阅项目中的 `<mcfile name="DEPLOYMENT_GUIDE.md" path="d:\Desktop\sqlite-system-app\DEPLOYMENT_GUIDE.md"></mcfile>` 文件，获取详细的部署步骤。

2. 使用我们提供的部署脚本自动生成配置文件:
   ```
   chmod +x generate_supervisor_config.py
   python3 generate_supervisor_config.py
   ```
   脚本会引导您输入必要的信息，并生成适合您环境的Supervisor配置文件。

#### 简要部署步骤
1. 安装系统依赖
   ```
   sudo apt update && sudo apt install -y python3-pip python3-venv supervisor
   ```

2. 创建并激活虚拟环境
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

3. 安装项目依赖
   ```
   pip install -r requirements.txt
   ```

4. 初始化数据库
   ```
   python init_db.py
   ```

5. 生成Supervisor配置文件 (推荐使用脚本)
   ```
   python3 generate_supervisor_config.py
   ```

6. 复制生成的配置文件到系统目录
   ```
   sudo cp supervisor.conf /etc/supervisor/conf.d/
   ```
   如果/etc/supervisor/conf.d/目录不存在，先创建:
   ```
   sudo mkdir -p /etc/supervisor/conf.d/
   ```

7. 创建日志目录
   ```
   mkdir -p logs
   ```

8. 更新Supervisor配置并启动服务
   ```
   sudo supervisorctl reread
   sudo supervisorctl update
   sudo supervisorctl start sqlite_system_app
   ```

9. 检查应用状态
   ```
   sudo supervisorctl status
   ```

应用将在端口5000上运行，可通过 http://<Jetson-Nano-IP>:5000 访问

### 部署问题排查
如果遇到部署相关问题，请参考 `<mcfile name="DEPLOYMENT_GUIDE.md" path="d:\Desktop\sqlite-system-app\DEPLOYMENT_GUIDE.md"></mcfile>` 文件中的"常见问题排查"部分。

### 性能优化建议
1. 关闭不必要的系统服务，释放Jetson Nano资源
2. 定期清理缓存目录 `cache/`
3. 考虑使用更高效的数据库（如PostgreSQL）以提高并发性能
4. 对于高并发场景，可以考虑使用Nginx作为反向代理服务器

### SQLite并发访问注意事项
SQLite在高并发写入场景下性能可能会下降。对于20个并发用户，建议:
1. 避免长时间的数据库事务
2. 使用连接池管理数据库连接
3. 考虑在非高峰时段进行数据备份和维护操作
4. 如性能问题持续存在，可考虑迁移到PostgreSQL或MySQL等数据库

3. 使用以下默认账户登录
   - 管理员账户: 用户名=admin, 密码=admin123
   - 普通用户可以通过注册功能创建

## 项目结构

```
/sqlite-system-app
  /app
    /forms       # 表单定义
    /models      # 数据模型
    /routes      # 路由和视图函数
  /cache        # 缓存目录
  /static       # 静态文件 (CSS, JavaScript)
  /templates    # HTML模板
  application.py # Flask应用入口
  config.py     # 应用配置
  init_db.py    # 数据库初始化脚本
  requirements.txt # 依赖包列表
  run.py        # 应用启动脚本
  README.md     # 项目说明
```

## API接口

管理员可以通过系统中的API接口文档页面（在管理菜单下）查看完整的API文档，也可以直接使用以下接口：

### 批量添加测试记录
URL: /records/batch-add
方法: POST
权限: 管理员
请求体格式:
```json
{
  "records": [
    {
      "device_code": "DEVICE001",
      "serial_number": 1,
      "test_item": "功能测试",
      "test_result": true,
      "test_time": "2023-10-01 12:00:00",
      "received_data": "测试数据...",
      "device_name": "测试设备",
      "device_type": "类型"
    }
  ]
}
```
请求参数说明:
- `device_code`: 设备编码 (必填)
- `serial_number`: 序列号 (必填)
- `test_item`: 测试项目 (必填)
- `test_result`: 测试结果 (必填，布尔值、整数或字符串"success")
- `test_time`: 测试时间 (可选，格式: YYYY-MM-DD HH:MM:SS 或 YYYY-MM-DDTHH:MM:SS)
- `received_data`: 接收数据 (可选)
- `device_name`: 设备名称 (可选，如果设备不存在则创建)
- `device_type`: 设备类型 (可选，如果设备不存在则创建)

响应格式:
```json
{
  "status": "success",
  "message": "成功添加 X 条记录，跳过 Y 条已存在记录。"
}
```

错误响应格式:
```json
{
  "status": "error",
  "message": "错误信息描述"
}
```

### 访问API文档页面
管理员可以通过导航栏中的"管理"下拉菜单访问API接口文档页面，查看所有可用API接口的详细信息。
      "test_item": "功能测试",
      "test_result": true,
      "test_time": "2023-10-01 12:00:00",
      "received_data": "测试数据...",
      "device_name": "测试设备",
      "device_type": "类型"
    }
  ]
}
```
响应格式:
```json
{
  "status": "success",
  "message": "成功添加 X 条记录，跳过 Y 条已存在记录。"
}
```

## 使用说明

### 普通用户
- 登录/注册账户
- 查看和添加测试记录
- 为测试记录添加标记
- 查看个人标记列表
- 导出测试记录为PDF

### 管理员
- 拥有普通用户的所有功能
- 用户管理（设置/撤销管理员权限，删除用户）
- 设备管理
- 批量删除测试记录
- 查看系统统计数据

## 注意事项
- 生产环境中请修改默认管理员密码
- 建议在生产环境中使用Nginx或Apache作为反向代理
- 定期备份数据库文件 (instance/test_system.db)
- 应用已配置文件系统缓存，缓存目录为/cache
- 为提高性能，生产环境中请确保FLASK_DEBUG设置为False

## 联系方式
如有任何问题或建议，请联系开发人员。