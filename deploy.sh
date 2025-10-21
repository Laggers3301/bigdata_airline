#!/bin/bash

# Django项目部署脚本

# 设置项目目录
PROJECT_DIR="/home/BD_lab4"
PROJECT_NAME="BD_lab4"

echo "开始部署Django项目..."

# 进入项目目录
cd $PROJECT_DIR

# 创建虚拟环境
echo "创建虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 安装依赖
echo "安装Python依赖..."
pip install --upgrade pip
pip install django==2.1.4
pip install mysqlclient
pip install gunicorn

# 收集静态文件
echo "收集静态文件..."
python manage.py collectstatic --noinput --settings=$PROJECT_NAME.settings_production

# 运行数据库迁移
echo "运行数据库迁移..."
python manage.py migrate --settings=$PROJECT_NAME.settings_production

# 创建Gunicorn配置文件
cat > gunicorn.conf.py << EOF
bind = "127.0.0.1:8000"
workers = 2
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2
preload_app = True
user = "www-data"
group = "www-data"
tmp_upload_dir = None
errorlog = "/var/log/gunicorn/error.log"
accesslog = "/var/log/gunicorn/access.log"
loglevel = "info"
EOF

# 创建systemd服务文件
sudo tee /etc/systemd/system/django.service > /dev/null << EOF
[Unit]
Description=Django application
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=$PROJECT_DIR
Environment="PATH=$PROJECT_DIR/venv/bin"
ExecStart=$PROJECT_DIR/venv/bin/gunicorn --config $PROJECT_DIR/gunicorn.conf.py $PROJECT_NAME.wsgi:application
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 创建日志目录
sudo mkdir -p /var/log/gunicorn
sudo chown www-data:www-data /var/log/gunicorn

# 重新加载systemd并启动服务
sudo systemctl daemon-reload
sudo systemctl enable django
sudo systemctl start django

echo "Django服务已启动！"
echo "检查服务状态：sudo systemctl status django"
echo "查看日志：sudo journalctl -u django -f"
