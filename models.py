"""数据库模型 —— 6张表：user、role、permission、file、user_role、role_permission"""


from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


# ==================== 中间表 ====================

user_role = db.Table(
    'user_role',
    db.Column('id', db.BigInteger, primary_key=True, autoincrement=True),
    db.Column('user_id', db.BigInteger, db.ForeignKey('user.id'), nullable=False),
    db.Column('role_id', db.BigInteger, db.ForeignKey('role.id'), nullable=False),
    db.Column('created_at', db.DateTime, default=datetime.now),
    db.UniqueConstraint('user_id', 'role_id', name='uq_user_role')
)

role_permission = db.Table(
    'role_permission',
    db.Column('id', db.BigInteger, primary_key=True, autoincrement=True),
    db.Column('role_id', db.BigInteger, db.ForeignKey('role.id'), nullable=False),
    db.Column('permission_id', db.BigInteger, db.ForeignKey('permission.id'), nullable=False),
    db.Column('created_at', db.DateTime, default=datetime.now),
    db.UniqueConstraint('role_id', 'permission_id', name='uq_role_permission')
)


# ==================== 数据表 ====================

class User(db.Model):
    """用户表"""
    __tablename__ = 'user'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名')
    password = db.Column(db.String(255), nullable=False, comment='密码（加密存储）')
    email = db.Column(db.String(100), comment='邮箱')
    status = db.Column(db.SmallInteger, default=1, comment='状态：0=禁用，1=正常')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    # 多对多 → 角色
    roles = db.relationship('Role', secondary=user_role, backref=db.backref('users', lazy='dynamic'))

    def set_password(self, raw_password):
        """加密存储密码"""
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        """校验密码"""
        return check_password_hash(self.password, raw_password)

    def has_role(self, role_code):
        """判断用户是否拥有某个角色"""
        return any(r.code == role_code for r in self.roles)

    def get_permissions(self):
        """获取用户所有权限code集合（通过角色汇总）"""
        codes = set()
        for role in self.roles:
            for perm in role.permissions:
                if perm.status == 1:
                    codes.add(perm.code)
        return codes

    def has_permission(self, perm_code):
        """判断用户是否拥有某个权限"""
        return perm_code in self.get_permissions()

    def to_dict(self):
        """序列化为字典（用于API返回）"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email or '',
            'status': self.status,
            'roles': [{'id': r.id, 'code': r.code, 'name': r.name} for r in self.roles],
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else '',
        }

    def __repr__(self):
        return f'<User {self.username}>'


class Role(db.Model):
    """角色表"""
    __tablename__ = 'role'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False, comment='角色名称')
    code = db.Column(db.String(50), unique=True, nullable=False, comment='角色编码（程序判断用）')
    description = db.Column(db.String(255), comment='角色描述')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    # 多对多 → 权限
    permissions = db.relationship('Permission', secondary=role_permission,
                                  backref=db.backref('roles', lazy='dynamic'))

    def to_dict(self):
        """序列化为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description or '',
            'permissions': [{'id': p.id, 'name': p.name, 'code': p.code} for p in self.permissions],
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else '',
        }

    def __repr__(self):
        return f'<Role {self.name}>'


class Permission(db.Model):
    """权限表（树形结构：菜单 + 按钮）"""
    __tablename__ = 'permission'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    parent_id = db.Column(db.BigInteger, db.ForeignKey('permission.id'), nullable=True,
                          comment='父级权限ID，空=顶级菜单')
    name = db.Column(db.String(50), nullable=False, comment='权限名称')
    code = db.Column(db.String(100), unique=True, comment='权限编码（如 user:create）')
    type = db.Column(db.SmallInteger, nullable=False, comment='类型：1=菜单，2=按钮')
    path = db.Column(db.String(200), comment='前端路由路径（菜单才有）')
    icon = db.Column(db.String(50), comment='图标')
    sort = db.Column(db.Integer, default=0, comment='排序号')
    status = db.Column(db.SmallInteger, default=1, comment='状态：0=禁用，1=正常')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    # 自引用：子级权限
    children = db.relationship('Permission',
                               backref=db.backref('parent', remote_side=[id]),
                               order_by='Permission.sort')

    def to_dict(self):
        return {
            'id': self.id,
            'parent_id': self.parent_id,
            'name': self.name,
            'code': self.code,
            'type': self.type,
            'path': self.path or '',
            'icon': self.icon or '',
            'sort': self.sort,
            'status': self.status,
        }

    def __repr__(self):
        return f'<Permission {self.name}>'


class File(db.Model):
    """文件资源表 —— 实现文件级 RBAC 权限控制"""
    __tablename__ = 'file'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False, comment='文件名')
    path = db.Column(db.String(500), comment='存储路径')
    file_type = db.Column(db.String(50), comment='文件类型（如 pdf, docx, xlsx）')
    size = db.Column(db.Integer, default=0, comment='文件大小(字节)')
    owner_id = db.Column(db.BigInteger, db.ForeignKey('user.id'), comment='上传者ID')
    role_can_read = db.Column(db.String(500), default='', comment='可读角色编码（逗号分隔）')
    role_can_write = db.Column(db.String(500), default='', comment='可写/更新角色编码')
    role_can_delete = db.Column(db.String(500), default='', comment='可删除角色编码')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    owner = db.relationship('User', backref=db.backref('files', lazy='dynamic'))

    def _parse_roles(self, role_field):
        """解析角色权限字段为集合"""
        if not role_field:
            return set()
        return set(c.strip() for c in role_field.split(',') if c.strip())

    def can_read(self, role_codes):
        """检查给定角色是否有读权限"""
        if not self.role_can_read:
            return True  # 未设置权限则所有人可读
        user_roles = set(role_codes)
        allowed = self._parse_roles(self.role_can_read)
        return bool(user_roles & allowed)

    def can_write(self, role_codes):
        """检查给定角色是否有写权限"""
        if not self.role_can_write:
            return False
        user_roles = set(role_codes)
        allowed = self._parse_roles(self.role_can_write)
        return bool(user_roles & allowed)

    def can_delete(self, role_codes):
        """检查给定角色是否有删除权限"""
        if not self.role_can_delete:
            return False
        user_roles = set(role_codes)
        allowed = self._parse_roles(self.role_can_delete)
        return bool(user_roles & allowed)

    def to_dict(self, user_role_codes=None):
        """序列化为字典，可选传入用户角色判断权限"""
        d = {
            'id': self.id,
            'name': self.name,
            'path': self.path or '',
            'file_type': self.file_type or '',
            'size': self.size,
            'size_display': self._format_size(),
            'owner_id': self.owner_id,
            'owner_name': self.owner.username if self.owner else '未知',
            'role_can_read': self.role_can_read or '',
            'role_can_write': self.role_can_write or '',
            'role_can_delete': self.role_can_delete or '',
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else '',
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else '',
        }
        if user_role_codes is not None:
            d['can_read'] = self.can_read(user_role_codes)
            d['can_write'] = self.can_write(user_role_codes)
            d['can_delete'] = self.can_delete(user_role_codes)
        return d

    def _format_size(self):
        """格式化文件大小显示"""
        size = self.size or 0
        if size < 1024:
            return f'{size} B'
        elif size < 1024 * 1024:
            return f'{size / 1024:.1f} KB'
        else:
            return f'{size / (1024 * 1024):.1f} MB'

    def __repr__(self):
        return f'<File {self.name}>'


# ==================== 种子数据 ====================

def init_seed_data():
    """初始化种子数据（角色 + 权限 + 管理员账号），已有数据则跳过"""

    # ---- 角色 ----
    if Role.query.count() == 0:
        roles_data = [
            {'name': '系统管理员', 'code': 'admin', 'description': '拥有全部权限'},
            {'name': '部门经理', 'code': 'manager', 'description': '管理用户和查看报表'},
            {'name': '内容编辑', 'code': 'editor', 'description': '管理内容'},
            {'name': '普通用户', 'code': 'viewer', 'description': '只读查看'},
            {'name': '人事专员', 'code': 'hr', 'description': '管理员工信息'},
            {'name': '财务人员', 'code': 'finance', 'description': '查看和导出报表'},
        ]
        for r in roles_data:
            db.session.add(Role(**r))
        db.session.commit()
        print('✅ 6个角色已创建')

    # ---- 权限 ----
    if Permission.query.count() == 0:
        perms_data = [
            # 仪表盘
            {'id': 1, 'parent_id': None, 'name': '仪表盘', 'code': 'dashboard',
             'type': 1, 'path': '/dashboard', 'icon': 'layui-icon-home', 'sort': 1},
            # 用户管理
            {'id': 2, 'parent_id': None, 'name': '用户管理', 'code': 'user:page',
             'type': 1, 'path': '/user/list', 'icon': 'layui-icon-user', 'sort': 2},
            {'id': 3, 'parent_id': 2, 'name': '新增用户', 'code': 'user:create',
             'type': 2, 'path': '', 'icon': '', 'sort': 1},
            {'id': 4, 'parent_id': 2, 'name': '编辑用户', 'code': 'user:update',
             'type': 2, 'path': '', 'icon': '', 'sort': 2},
            {'id': 5, 'parent_id': 2, 'name': '删除用户', 'code': 'user:delete',
             'type': 2, 'path': '', 'icon': '', 'sort': 3},
            # 角色管理
            {'id': 6, 'parent_id': None, 'name': '角色管理', 'code': 'role:page',
             'type': 1, 'path': '/role/list', 'icon': 'layui-icon-auz', 'sort': 3},
            {'id': 7, 'parent_id': 6, 'name': '分配角色', 'code': 'role:assign',
             'type': 2, 'path': '', 'icon': '', 'sort': 1},
            # 内容管理
            {'id': 8, 'parent_id': None, 'name': '内容管理', 'code': 'content:page',
             'type': 1, 'path': '/content/list', 'icon': 'layui-icon-read', 'sort': 4},
            {'id': 9, 'parent_id': 8, 'name': '发布内容', 'code': 'content:publish',
             'type': 2, 'path': '', 'icon': '', 'sort': 1},
            # 报表中心
            {'id': 10, 'parent_id': None, 'name': '报表中心', 'code': 'report:page',
             'type': 1, 'path': '/report/list', 'icon': 'layui-icon-chart', 'sort': 5},
            {'id': 11, 'parent_id': 10, 'name': '导出报表', 'code': 'report:export',
             'type': 2, 'path': '', 'icon': '', 'sort': 1},
        ]
        for p in perms_data:
            db.session.add(Permission(**p))
        db.session.commit()
        print('✅ 11个权限已创建')

    # ---- 给角色分配权限 ----
    admin_role = Role.query.filter_by(code='admin').first()
    if admin_role and len(admin_role.permissions) == 0:
        all_perms = Permission.query.all()
        role_perm_map = {
            'admin':   [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],  # 全部
            'manager': [1, 2, 3, 4, 6, 7, 10, 11],             # 仪表盘、用户增编查、角色、报表
            'editor':  [1, 8, 9],                               # 仪表盘、内容管理
            'viewer':  [1],                                     # 只看仪表盘
            'hr':      [1, 2, 3, 4],                            # 仪表盘、用户增编查
            'finance': [1, 10, 11],                              # 仪表盘、报表
        }
        for role_code, perm_ids in role_perm_map.items():
            role = Role.query.filter_by(code=role_code).first()
            if role:
                role.permissions = [p for p in all_perms if p.id in perm_ids]
        db.session.commit()
        print('✅ 角色权限已分配')

    # ---- 默认管理员用户 ----
    if User.query.count() == 0:
        users_data = [
            ('admin', 'admin123', 'admin@example.com'),
            ('manager', 'admin123', 'manager@example.com'),
            ('editor', 'admin123', 'editor@example.com'),
            ('viewer', 'admin123', 'viewer@example.com'),
            ('hr', 'admin123', 'hr@example.com'),
            ('finance', 'admin123', 'finance@example.com'),
        ]
        for username, pwd, email in users_data:
            user = User(username=username, email=email)
            user.set_password(pwd)
            db.session.add(user)
        db.session.commit()

        # 绑定角色（每个用户对应同名角色）
        for username, _, _ in users_data:
            user = User.query.filter_by(username=username).first()
            role = Role.query.filter_by(code=username).first()
            if user and role:
                user.roles.append(role)
        db.session.commit()
        print('✅ 6个用户已创建并绑定角色')

    # ---- 示例文件数据 ----
    if File.query.count() == 0:
        admin_user = User.query.filter_by(username='admin').first()
        files_data = [
            {'name': '员工手册.pdf', 'path': '/files/employee_handbook.pdf', 'file_type': 'pdf',
             'size': 2048000, 'role_can_read': 'admin,manager,hr,editor,viewer,finance',
             'role_can_write': 'admin,hr', 'role_can_delete': 'admin'},
            {'name': '财务报表_2024Q4.xlsx', 'path': '/files/finance_2024Q4.xlsx', 'file_type': 'xlsx',
             'size': 512000, 'role_can_read': 'admin,manager,finance',
             'role_can_write': 'admin,finance', 'role_can_delete': 'admin,finance'},
            {'name': '系统架构设计文档.docx', 'path': '/files/arch_design.docx', 'file_type': 'docx',
             'size': 1024000, 'role_can_read': 'admin,manager,editor,viewer',
             'role_can_write': 'admin,editor', 'role_can_delete': 'admin'},
            {'name': '员工薪资表_2025.xlsx', 'path': '/files/salary_2025.xlsx', 'file_type': 'xlsx',
             'size': 307200, 'role_can_read': 'admin,manager,hr,finance',
             'role_can_write': 'admin,hr', 'role_can_delete': 'admin,hr'},
            {'name': '市场推广方案.pptx', 'path': '/files/marketing_plan.pptx', 'file_type': 'pptx',
             'size': 5120000, 'role_can_read': 'admin,manager,editor,viewer',
             'role_can_write': 'admin,editor', 'role_can_delete': 'admin,editor'},
        ]
        for f in files_data:
            f['owner_id'] = admin_user.id if admin_user else 1
            db.session.add(File(**f))
        db.session.commit()
        print('✅ 5个示例文件已创建')

    print('🎉 初始化完成！')
