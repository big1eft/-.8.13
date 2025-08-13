#!/usr/bin/env python3

import os
import sys

def generate_supervisor_config():
    print("=== Jetson Nano 测试记录管理系统部署助手 ===")
    print("此脚本将帮助您生成适合您环境的Supervisor配置文件。")
    print("请输入以下信息：\n")

    # 获取用户输入
    venv_path = input("1. 虚拟环境路径 (例如: /home/ubuntu/venv): ").strip()
    project_path = input("2. 项目路径 (例如: /home/ubuntu/sqlite-system-app): ").strip()
    username = input("3. 运行应用的用户名 (例如: ubuntu): ").strip()

    # 验证输入
    if not venv_path or not project_path or not username:
        print("错误: 所有字段都是必填的!")
        sys.exit(1)

    # 确保路径末尾没有斜杠
    venv_path = venv_path.rstrip('/')
    project_path = project_path.rstrip('/')

    # 生成配置内容
    config_content = f"""[program:sqlite_system_app]
# 命令路径
command={venv_path}/bin/gunicorn -c gunicorn.conf.py application:app

# 项目目录
irectory={project_path}

# 运行用户
user={username}

autostart=true          ; 随Supervisor启动而启动
autorestart=true        ; 进程崩溃时自动重启
startsecs=10            ; 启动10秒后没有异常退出，就当作正常启动
startretries=3          ; 启动失败自动重试次数

# 日志配置
stdout_logfile={project_path}/logs/supervisor_stdout.log
stderr_logfile={project_path}/logs/supervisor_stderr.log
stdout_logfile_maxbytes=50MB
stdout_logfile_backups=10

# 环境变量
environment=PATH="{venv_path}/bin:%(ENV_PATH)s",
            FLASK_CONFIG="production",
            FLASK_DEBUG="False"

[supervisord]
# 日志配置
logfile={project_path}/logs/supervisord.log
logfile_maxbytes=50MB
logfile_backups=10
loglevel=info
pidfile=/tmp/supervisord.pid
nodaemon=false
minfds=1024
minprocs=200

[rpcinterface:supervisor]
supervisor.rpcinterface_factory = supervisor.rpcinterface:make_main_rpcinterface

[supervisorctl]
serverurl=unix:///tmp/supervisor.sock  ; 必须与supervisord配置中的相同

; 包含其他配置文件
efiles = relative/directory/*.ini
"""

    # 写入配置文件
    output_path = os.path.join(project_path, 'supervisor.conf')
    try:
        with open(output_path, 'w') as f:
            f.write(config_content)
        print(f"\n成功生成配置文件: {output_path}")
    except Exception as e:
        print(f"错误: 无法写入配置文件: {e}")
        sys.exit(1)

    # 显示下一步操作指南
    print("\n=== 下一步部署步骤 ===")
    print("1. 确保已安装Supervisor:")
    print("   sudo apt install -y supervisor")
    print("2. 确保已创建日志目录:")
    print(f"   mkdir -p {project_path}/logs")
    print("3. 复制生成的配置文件到Supervisor目录:")
    print(f"   sudo cp {output_path} /etc/supervisor/conf.d/")
    print("   如果/etc/supervisor/conf.d/目录不存在，先创建:")
    print("   sudo mkdir -p /etc/supervisor/conf.d/")
    print("4. 更新Supervisor配置并启动服务:")
    print("   sudo supervisorctl reread")
    print("   sudo supervisorctl update")
    print("   sudo supervisorctl start sqlite_system_app")
    print("5. 检查应用状态:")
    print("   sudo supervisorctl status")
    print("\n应用将在端口5000上运行，可通过 http://<Jetson-Nano-IP>:5000 访问")

if __name__ == '__main__':
    generate_supervisor_config()