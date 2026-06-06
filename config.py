"""应用配置文件"""


class Config:
    # Flask 密钥
    SECRET_KEY = 'rbac-dev-secret-key'

    # MySQL 连接地址
    # 格式: mysql+pymysql://用户名:密码@主机:端口/数据库名
    # ⚠️ 请把 root 后面的 123456 改成你的 MySQL root 密码
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:2006@localhost:3306/rbac_db'

    # 关闭追踪，节省资源
    SQLALCHEMY_TRACK_MODIFICATIONS = False
