# Gunicorn配置文件 - 针对Jetson Nano优化

# 绑定地址和端口
bind = '0.0.0.0:5000'

# 工作进程数，根据Jetson Nano的CPU核心数设置
# Jetson Nano有4个核心，设置为(2*CPU核心数)+1
workers = 5

# 每个工作进程的线程数
threads = 2

# 工作模式，使用异步工作模式以提高并发能力
worker_class = 'gthread'

# 最大并发连接数
worker_connections = 1000

# 超时时间（秒）
timeout = 30

# 保持连接时间（秒）
keepalive = 2

# 访问日志文件
accesslog = 'logs/gunicorn_access.log'

# 错误日志文件
errorlog = 'logs/gunicorn_error.log'

# 日志级别
loglevel = 'info'

# 进程名称
proc_name = 'sqlite_system_app'

# 启动前钩子，创建日志目录
def on_starting(server):
    import os
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"日志目录已创建: {log_dir}")