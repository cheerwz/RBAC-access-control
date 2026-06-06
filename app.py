"""RBAC 权限管理系统 —— Flask 入口"""

from functools import wraps
import click
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from config import Config
from models import db, User, Role, Permission, File, init_seed_data

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


# ==================== 命令行：一键建表 + 填充种子数据 ====================

@app.cli.command('init-db')
@click.option('--force', is_flag=True, help='强制重建：先删除所有旧表再建表')
def init_db_command(force):
    """运行: flask init-db [--force] —— 自动建表并填充初始数据"""
    with app.app_context():
        if force:
            db.drop_all()
            print('✅ 旧表已删除')
        db.create_all()
        print('✅ 数据库表已创建')
        init_seed_data()


# ==================== 辅助函数 ====================

def login_required(view_func):
    """装饰器：要求登录才能访问"""
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        return view_func(*args, **kwargs)
    return wrapper


def api_login_required(view_func):
    """装饰器：要求登录才能访问API（返回JSON）"""
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'code': 401, 'msg': '请先登录'}), 401
        return view_func(*args, **kwargs)
    return wrapper


def get_current_user():
    """获取当前登录用户对象"""
    if 'user_id' not in session:
        return None
    return db.session.get(User, session['user_id'])


def require_permission(perm_code):
    """装饰器：要求用户拥有指定权限才能访问API"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                return jsonify({'code': 401, 'msg': '请先登录'}), 401
            user = db.session.get(User, session['user_id'])
            if user is None:
                session.clear()
                return jsonify({'code': 401, 'msg': '用户不存在'}), 401
            if not user.has_permission(perm_code):
                return jsonify({'code': 403, 'msg': '权限不足'}), 403
            return view_func(*args, **kwargs)
        return wrapper
    return decorator


# ==================== 页面路由 ====================

@app.route('/')
def login_page():
    """登录页面"""
    return render_template('index.html')


@app.route('/login', methods=['POST'])
def login():
    """处理登录请求"""
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')

    if not username or not password:
        return render_template('index.html', error='用户名和密码不能为空')

    user = User.query.filter_by(username=username).first()

    if user is None:
        return render_template('index.html', error='用户不存在')

    if not user.check_password(password):
        return render_template('index.html', error='密码错误')

    if user.status == 0:
        return render_template('index.html', error='账号已被禁用')

    session['user_id'] = user.id
    session['username'] = user.username

    return redirect(url_for('admin_page'))


@app.route('/logout')
def logout():
    """退出登录"""
    session.clear()
    return redirect(url_for('login_page'))


@app.route('/admin')
@login_required
def admin_page():
    """后台首页"""
    user = get_current_user()
    if user is None:
        session.clear()
        return redirect(url_for('login_page'))

    roles = [r.name for r in user.roles]
    permissions = user.get_permissions()

    # 构建菜单树（只返回当前用户有权限的菜单）
    menus = build_menu_tree(user)

    return render_template('admin.html',
                           username=user.username,
                           roles=roles,
                           permissions=permissions,
                           menus=menus)


def build_menu_tree(user):
    """根据用户权限构建菜单树"""
    user_perms = user.get_permissions()
    all_menus = Permission.query.filter(
        Permission.type == 1,
        Permission.status == 1,
    ).order_by(Permission.sort).all()

    menus = []
    for menu in all_menus:
        if menu.code in user_perms:
            menus.append(menu.to_dict())
    return menus


# ==================== API：当前用户信息 ====================

@app.route('/api/current_user')
@api_login_required
def api_current_user():
    """获取当前登录用户信息"""
    user = get_current_user()
    roles = [r.name for r in user.roles]
    role_codes = [r.code for r in user.roles]
    return jsonify({
        'code': 0,
        'data': {
            'id': user.id,
            'username': user.username,
            'email': user.email or '',
            'roles': [{'id': r.id, 'code': r.code, 'name': r.name} for r in user.roles],
            'role_names': roles,
            'role_codes': role_codes,
            'permissions': list(user.get_permissions()),
        }
    })


# ==================== API：仪表盘 ====================

@app.route('/api/dashboard')
@api_login_required
def api_dashboard():
    """仪表盘统计数据"""
    user_count = User.query.count()
    role_count = Role.query.count()
    perm_count = Permission.query.count()
    file_count = File.query.count()

    return jsonify({
        'code': 0,
        'data': {
            'user_count': user_count,
            'role_count': role_count,
            'perm_count': perm_count,
            'file_count': file_count,
        }
    })


# ==================== API：用户管理 ====================

@app.route('/api/users')
@api_login_required
@require_permission('user:page')
def api_user_list():
    """获取用户列表"""
    users = User.query.order_by(User.id.asc()).all()
    return jsonify({
        'code': 0,
        'data': [u.to_dict() for u in users]
    })


@app.route('/api/users', methods=['POST'])
@api_login_required
@require_permission('user:create')
def api_user_create():
    """新增用户"""
    data = request.get_json()
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    email = (data.get('email') or '').strip()

    if not username or not password:
        return jsonify({'code': 1, 'msg': '用户名和密码不能为空'})

    if User.query.filter_by(username=username).first():
        return jsonify({'code': 1, 'msg': '用户名已存在'})

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({'code': 0, 'msg': '用户创建成功'})


@app.route('/api/users/<int:user_id>', methods=['PUT'])
@api_login_required
@require_permission('user:update')
def api_user_update(user_id):
    """编辑用户信息"""
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({'code': 1, 'msg': '用户不存在'})

    data = request.get_json()
    email = (data.get('email') or '').strip()
    status = data.get('status')

    if email:
        user.email = email
    if status is not None:
        user.status = int(status)

    # 如果提供了新密码则更新
    new_password = data.get('password')
    if new_password:
        user.set_password(new_password)

    db.session.commit()
    return jsonify({'code': 0, 'msg': '用户更新成功'})


@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@api_login_required
@require_permission('user:delete')
def api_user_delete(user_id):
    """删除用户"""
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({'code': 1, 'msg': '用户不存在'})

    # 不允许删除自己
    if user.id == session['user_id']:
        return jsonify({'code': 1, 'msg': '不能删除自己'})

    # 清空用户的角色关联
    user.roles = []
    db.session.commit()

    db.session.delete(user)
    db.session.commit()
    return jsonify({'code': 0, 'msg': '用户删除成功'})


@app.route('/api/users/<int:user_id>/roles', methods=['PUT'])
@api_login_required
@require_permission('role:assign')
def api_user_assign_roles(user_id):
    """给用户分配角色"""
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({'code': 1, 'msg': '用户不存在'})

    data = request.get_json()
    role_ids = data.get('role_ids', [])

    roles = Role.query.filter(Role.id.in_(role_ids)).all()
    user.roles = roles
    db.session.commit()

    return jsonify({'code': 0, 'msg': '角色分配成功'})


# ==================== API：角色管理 ====================

@app.route('/api/roles')
@api_login_required
@require_permission('role:page')
def api_role_list():
    """获取角色列表"""
    roles = Role.query.order_by(Role.id.asc()).all()
    return jsonify({
        'code': 0,
        'data': [{
            'id': r.id,
            'name': r.name,
            'code': r.code,
            'description': r.description or '',
            'permission_ids': [p.id for p in r.permissions],
            'permission_names': [p.name for p in r.permissions],
            'created_at': r.created_at.strftime('%Y-%m-%d %H:%M:%S') if r.created_at else '',
        } for r in roles]
    })


@app.route('/api/roles', methods=['POST'])
@api_login_required
@require_permission('role:assign')
def api_role_create():
    """新增角色"""
    data = request.get_json()
    name = (data.get('name') or '').strip()
    code = (data.get('code') or '').strip()
    description = (data.get('description') or '').strip()

    if not name or not code:
        return jsonify({'code': 1, 'msg': '角色名称和编码不能为空'})

    if Role.query.filter_by(code=code).first():
        return jsonify({'code': 1, 'msg': '角色编码已存在'})

    role = Role(name=name, code=code, description=description)
    db.session.add(role)
    db.session.commit()

    return jsonify({'code': 0, 'msg': '角色创建成功'})


@app.route('/api/roles/<int:role_id>', methods=['PUT'])
@api_login_required
@require_permission('role:assign')
def api_role_update(role_id):
    """编辑角色"""
    role = db.session.get(Role, role_id)
    if role is None:
        return jsonify({'code': 1, 'msg': '角色不存在'})

    data = request.get_json()
    name = (data.get('name') or '').strip()
    description = (data.get('description') or '').strip()

    if name:
        role.name = name
    if description:
        role.description = description

    db.session.commit()
    return jsonify({'code': 0, 'msg': '角色更新成功'})


@app.route('/api/roles/<int:role_id>', methods=['DELETE'])
@api_login_required
@require_permission('role:assign')
def api_role_delete(role_id):
    """删除角色"""
    role = db.session.get(Role, role_id)
    if role is None:
        return jsonify({'code': 1, 'msg': '角色不存在'})

    # 清空关联
    role.permissions = []
    role.users = []
    db.session.commit()

    db.session.delete(role)
    db.session.commit()
    return jsonify({'code': 0, 'msg': '角色删除成功'})


@app.route('/api/roles/<int:role_id>/permissions', methods=['PUT'])
@api_login_required
@require_permission('role:assign')
def api_role_assign_permissions(role_id):
    """给角色分配权限"""
    role = db.session.get(Role, role_id)
    if role is None:
        return jsonify({'code': 1, 'msg': '角色不存在'})

    data = request.get_json()
    perm_ids = data.get('permission_ids', [])

    perms = Permission.query.filter(Permission.id.in_(perm_ids)).all()
    role.permissions = perms
    db.session.commit()

    return jsonify({'code': 0, 'msg': '权限分配成功'})


# ==================== API：权限查询 ====================

@app.route('/api/permissions')
@api_login_required
def api_permission_list():
    """获取权限树"""
    perms = Permission.query.filter(Permission.status == 1).order_by(Permission.sort).all()

    # 构建树形结构
    perm_map = {}
    tree = []
    for p in perms:
        node = p.to_dict()
        node['children'] = []
        perm_map[p.id] = node

    for p in perms:
        if p.parent_id and p.parent_id in perm_map:
            perm_map[p.parent_id]['children'].append(perm_map[p.id])
        else:
            tree.append(perm_map[p.id])

    return jsonify({'code': 0, 'data': tree})


# ==================== API：文件资源管理 ====================

@app.route('/api/files')
@api_login_required
def api_file_list():
    """获取文件列表（按角色权限过滤）"""
    user = get_current_user()
    user_role_codes = [r.code for r in user.roles]
    is_admin = 'admin' in user_role_codes

    files = File.query.order_by(File.id.desc()).all()

    # 过滤：admin 看全部，其他角色只看有读权限的文件
    if is_admin:
        result = [f.to_dict(user_role_codes) for f in files]
    else:
        result = [f.to_dict(user_role_codes) for f in files if f.can_read(user_role_codes)]

    return jsonify({'code': 0, 'data': result})


@app.route('/api/files', methods=['POST'])
@api_login_required
def api_file_create():
    """新增文件"""
    user = get_current_user()
    data = request.get_json()

    name = (data.get('name') or '').strip()
    file_type = (data.get('file_type') or '').strip()
    size = data.get('size', 0)
    path = (data.get('path') or '').strip()
    role_can_read = (data.get('role_can_read') or '').strip()
    role_can_write = (data.get('role_can_write') or '').strip()
    role_can_delete = (data.get('role_can_delete') or '').strip()

    if not name:
        return jsonify({'code': 1, 'msg': '文件名不能为空'})

    f = File(
        name=name,
        path=path or f'/files/{name}',
        file_type=file_type,
        size=int(size),
        owner_id=user.id,
        role_can_read=role_can_read,
        role_can_write=role_can_write,
        role_can_delete=role_can_delete,
    )
    db.session.add(f)
    db.session.commit()

    return jsonify({'code': 0, 'msg': '文件添加成功'})


@app.route('/api/files/<int:file_id>', methods=['PUT'])
@api_login_required
def api_file_update(file_id):
    """编辑文件信息和权限"""
    f = db.session.get(File, file_id)
    if f is None:
        return jsonify({'code': 1, 'msg': '文件不存在'})

    user = get_current_user()
    user_role_codes = [r.code for r in user.roles]

    # 检查写权限
    if 'admin' not in user_role_codes and not f.can_write(user_role_codes):
        return jsonify({'code': 403, 'msg': '没有写入权限'}), 403

    data = request.get_json()
    if 'name' in data:
        f.name = data['name'].strip()
    if 'file_type' in data:
        f.file_type = data['file_type'].strip()
    if 'size' in data:
        f.size = int(data['size'])
    if 'path' in data:
        f.path = data['path'].strip()
    if 'role_can_read' in data:
        f.role_can_read = data['role_can_read'].strip()
    if 'role_can_write' in data:
        f.role_can_write = data['role_can_write'].strip()
    if 'role_can_delete' in data:
        f.role_can_delete = data['role_can_delete'].strip()

    db.session.commit()
    return jsonify({'code': 0, 'msg': '文件更新成功'})


@app.route('/api/files/<int:file_id>', methods=['DELETE'])
@api_login_required
def api_file_delete(file_id):
    """删除文件（需角色有删除权限）"""
    f = db.session.get(File, file_id)
    if f is None:
        return jsonify({'code': 1, 'msg': '文件不存在'})

    user = get_current_user()
    user_role_codes = [r.code for r in user.roles]

    if 'admin' not in user_role_codes and not f.can_delete(user_role_codes):
        return jsonify({'code': 403, 'msg': '没有删除权限'}), 403

    db.session.delete(f)
    db.session.commit()
    return jsonify({'code': 0, 'msg': '文件删除成功'})


# ==================== API：获取全部角色列表（供前端下拉选择） ====================

@app.route('/api/roles/all')
@api_login_required
def api_roles_all():
    """获取全部角色简单列表"""
    roles = Role.query.order_by(Role.id.asc()).all()
    return jsonify({
        'code': 0,
        'data': [{'id': r.id, 'name': r.name, 'code': r.code} for r in roles]
    })


# ==================== 启动 ====================

if __name__ == '__main__':
    app.run(debug=True)
