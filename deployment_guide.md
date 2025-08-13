# Jetson Nano 部署指南

本指南将帮助您在Jetson Nano上部署测试记录管理系统。

## 前提条件
- Jetson Nano开发板
- Ubuntu 18.04操作系统
- 已连接到网络
- Python 3.6+已安装

## 步骤1: 准备项目
1. 将项目复制到Jetson Nano上
   ```
   git clone <项目仓库地址>
   # 或使用USB等其他方式复制项目文件
   ```

2. 进入项目目录
   ```
   cd sqlite-system-app
   ```

## 步骤2: 创建并配置虚拟环境
1. 创建虚拟环境
   ```
   python3 -m venv venv
   ```

2. 激活虚拟环境
   ```
   source venv/bin/activate
   ```

3. 安装项目依赖
   ```
   pip install -r requirements.txt
   ```

## 步骤3: 初始化数据库
```
python init_db.py
```
这将创建数据库文件和初始表结构，并添加一个管理员用户和示例设备数据。

## 步骤4: 生成Supervisor配置文件
我们提供了一个脚本来帮助您生成适合您环境的Supervisor配置文件。

1. 确保脚本具有执行权限
   ```
   chmod +x generate_supervisor_config.py
   ```

2. 运行脚本
   ```
   python3 generate_supervisor_config.py
   ```

3. 根据提示输入以下信息:
   - 虚拟环境路径 (例如: /home/ubuntu/venv)
   - 项目路径 (例如: /home/ubuntu/sqlite-system-app)
   - 运行应用的用户名 (例如: ubuntu)

4. 脚本将生成一个适合您环境的supervisor.conf文件

## 步骤5: 安装并配置Supervisor
1. 安装Supervisor
   ```
   sudo apt install -y supervisor
   ```

2. 确保日志目录已创建
   ```
   mkdir -p logs
   ```

3. 复制生成的配置文件到Supervisor目录
   ```
   sudo cp supervisor.conf /etc/supervisor/conf.d/
   ```
   如果/etc/supervisor/conf.d/目录不存在，先创建:
   ```
   sudo mkdir -p /etc/supervisor/conf.d/
   ```

4. 更新Supervisor配置并启动服务
   ```
   sudo supervisorctl reread
   sudo supervisorctl update
   sudo supervisorctl start sqlite_system_app
   ```

5. 检查应用状态
   ```
   sudo supervisorctl status
   ```

## 步骤6: 访问应用
应用将在端口5000上运行，可通过以下地址访问:
```
http://<Jetson-Nano-IP>:5000
```

使用以下默认账户登录:
- 管理员账户: 用户名=admin, 密码=admin123
- 普通用户可以通过注册功能创建

## 常见问题排查
1. **无法访问应用**: 检查Jetson Nano的IP地址是否正确，确保端口5000未被防火墙阻止

2. **Supervisor相关问题**:
   - 检查Supervisor服务状态: `sudo service supervisor status`
   - 如果服务未运行，启动它: `sudo service supervisor start`
   - 检查配置文件语法: `sudo supervisorctl reread`

3. **数据库连接问题**:
   - 确保instance目录存在且有写入权限
   - 检查数据库文件是否已创建: `ls -la instance/`

4. **依赖安装问题**:
   - 确保pip已更新: `pip install --upgrade pip`
   - 尝试重新安装依赖: `pip install -r requirements.txt`

如果遇到其他问题，请查看日志文件获取更多信息:
- 应用日志: logs/supervisor_stdout.log 和 logs/supervisor_stderr.log
- Supervisor日志: logs/supervisord.log