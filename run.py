import os
import sys
from application import create_app

# 设置环境变量
os.environ.setdefault('FLASK_APP', 'application.py')

# 确保缓存目录存在
cache_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
if not os.path.exists(cache_dir):
    try:
        os.makedirs(cache_dir)
        print(f"缓存目录已创建: {cache_dir}")
    except Exception as e:
        print(f"创建缓存目录失败: {e}", file=sys.stderr)

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

if __name__ == '__main__':
    # 从环境变量获取主机和端口设置，提供默认值
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', '5000'))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    app.run(host=host, port=port, debug=debug)