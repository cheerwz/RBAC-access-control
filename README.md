# 🔐 RBAC 权限管理系统

> 基于 **Flask + MySQL** 的角色访问控制（RBAC）权限管理系统  
> 软件安全课程设计项目

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.2-lightgrey?logo=flask)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?logo=mysql)
![LayUI](https://img.shields.io/badge/LayUI-2.13-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📑 目录

- [项目简介](#项目简介)
- [功能特性](#功能特性)
- [技术栈](#技术栈)
- [快速开始](#快速开始)
- [默认账号](#默认账号)
- [数据库设计](#数据库设计)
- [权限矩阵](#权限矩阵)
- [项目结构](#项目结构)
- [API 接口文档](#api-接口文档)
- [系统截图](#系统截图)
- [常见问题](#常见问题)
- [课程要求对照](#课程要求对照)
- [待完善功能](#待完善功能)
- [许可证](#许可证)

---

## 项目简介

本项目实现了一个完整的 **RBAC（Role-Based Access Control）** 权限管理系统，涵盖"用户 → 角色 → 权限"三层授权模型，并扩展了**文件级资源访问控制**（读、写、删除权限按角色隔离）。

系统采用 Flask 作为 Web 后端框架，MySQL 作为数据库，LayUI 构建后台管理界面，适用于软件安全课程中**访问控制**章节的学习与演示。

### 核心设计理念

```
用户(User) ──多对多──▶ 角色(Role) ──多对多──▶ 权限(Permission)
                                                    │
                                            ┌───────┼───────┐
                                           菜单     按钮     接口
                                          
文件(File) ──按角色控制──▶ 读(Read) / 写(Write) / 删除(Delete)
```

---

## 功能特性

### 🔑 认证与授权
- ✅ 用户登录认证（Session 管理 + 密码哈希存储）
- ✅ 基于装饰器的接口级权限校验（`@require_permission`）
- ✅ 未登录拦截（重定向登录页 / API 返回 401）
- ✅ 角色-权限矩阵自动生效

### 👤 用户管理
- ✅ 用户增删改查（CRUD）
- ✅ 为用户分配一个或多个角色
- ✅ 用户状态管理（启用 / 禁用）
- ✅ 用户搜索过滤

### 🔑 角色管理
- ✅ 角色增删改查（CRUD）
- ✅ 树形权限选择器（为角色分配权限）
- ✅ 支持 6 个预置角色

### 📁 文件资源管理
- ✅ 文件元信息管理（名称、类型、大小、上传者）
- ✅ **按角色控制**读权限、写权限、删除权限
- ✅ 权限字段为逗号分隔的角色编码，灵活可配
- ✅ 前端根据用户角色自动判断是否显示操作按钮

### 🎨 界面体验
- ✅ 美观的渐变登录页（粒子动画背景 + 演示账号提示）
- ✅ 侧边栏导航（根据权限动态渲染菜单）
- ✅ 面包屑导航（实时更新当前位置）
- ✅ 统计仪表盘（用户数 / 角色数 / 文件数 / 权限数）
- ✅ 操作确认框 + Toast 提示反馈
- ✅ 角色彩色标签 + 权限徽章

---

## 技术栈

| 层级 | 技术 | 版本 | 说明 |
|------|------|------|------|
| **后端框架** | Flask | 3.2.x | Python Web 微框架 |
| **ORM** | Flask-SQLAlchemy | 3.1.x | 数据库抽象层 |
| **数据库驱动** | PyMySQL | 1.1.x | MySQL Python 连接器 |
| **数据库** | MySQL | 8.0+ | 关系型数据库 |
| **前端 UI** | LayUI | 2.13.7 | 国产经典模块化前端框架 |
| **密码加密** | Werkzeug Security | — | `generate_password_hash` / `check_password_hash` |
| **模板引擎** | Jinja2 | — | Flask 内置模板引擎 |

---

## 快速开始

### 环境要求

| 软件 | 最低版本 | 说明 |
|------|----------|------|
| Python | 3.10+ | 推荐 3.13 |
| MySQL | 8.0+ | 或 MariaDB 10.5+ |
| pip | 最新版 | Python 包管理器 |

### 安装步骤

#### 1. 克隆项目 / 进入目录

```bash
cd RBAC系统设计
```

#### 2. 创建虚拟环境并安装依赖

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境（Windows）
.venv\Scripts\activate

# 激活虚拟环境（macOS / Linux）
source .venv/bin/activate

# 安装依赖
pip install flask flask-sqlalchemy pymysql
```

#### 3. 配置数据库

编辑 `config.py`，修改 MySQL 连接信息：

```python
class Config:
    SECRET_KEY = 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@localhost:3306/rbac_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

在 MySQL 中创建数据库：

```sql
CREATE DATABASE IF NOT EXISTS rbac_db
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
```

#### 4. 初始化数据表

```bash
# 普通初始化（首次部署）
flask init-db

# 强制重建（已有旧数据需要重置时使用）
flask init-db --force
```

初始化后将自动创建：
- 6 张数据库表
- 6 个角色 + 11 个权限 + 角色-权限关联
- 6 个默认用户 + 用户-角色关联
- 5 个示例文件

#### 5. 启动项目

```bash
# Windows
PYTHONIOENCODING=utf-8 python app.py

# macOS / Linux
python app.py
```

打开浏览器访问：**http://localhost:5000**

---

## 默认账号

所有账号的初始密码均为 **`admin123`**：

| 用户名 | 角色 | 权限说明 |
|--------|------|----------|
| `admin` | 系统管理员 | 🟢 全部权限（11个） |
| `manager` | 部门经理 | 🔵 仪表盘、用户管理、角色管理、报表（8个） |
| `editor` | 内容编辑 | 🟡 仪表盘、内容管理（3个） |
| `viewer` | 普通用户 | ⚪ 仅仪表盘（1个） |
| `hr` | 人事专员 | 🟣 仪表盘、用户增编查（4个） |
| `finance` | 财务人员 | 🔴 仪表盘、报表中心（3个） |

> ⚠️ **安全提示**：演示环境使用统一弱密码，生产环境请务必修改！

---

## 数据库设计

### ER 图（文字描述）

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│     user     │     │  user_role   │     │     role     │
├──────────────┤     ├──────────────┤     ├──────────────┤
│ id (PK)      │──┐  │ id (PK)      │  ┌──│ id (PK)      │
│ username     │  └──│ user_id (FK) │──┘  │ name         │
│ password     │     │ role_id (FK) │     │ code (UK)    │
│ email        │     │ created_at   │     │ description  │
│ status       │     └──────────────┘     │ created_at   │
│ created_at   │                          └──────────────┘
└──────────────┘                                   │
       │                                           │
       │                                    role_permission
       │                                    ┌──────────────┐
       │                                    │ id (PK)      │
       ▼                                    │ role_id (FK) │──┐
┌──────────────┐                             │ perm_id (FK) │  │
│     file     │                             │ created_at   │  │
├──────────────┤                             └──────────────┘  │
│ id (PK)      │                                                │
│ name         │                                                │
│ path         │                             ┌──────────────┐  │
│ file_type    │                             │  permission  │  │
│ size         │                             ├──────────────┤  │
│ owner_id(FK) │─── user.id                  │ id (PK)      │──┘
│ role_can_read│                             │ parent_id(FK)│──┐(自引用)
│ role_can_wr..│                             │ name         │  │
│ role_can_del │                             │ code (UK)    │  │
│ created_at   │                             │ type         │  │
│ updated_at   │                             │ path         │  │
└──────────────┘                             │ icon         │  │
                                             │ sort         │  │
                                             │ status       │  │
                                             │ created_at   │  │
                                             └──────────────┘──┘
```

### 表结构说明

#### user（用户表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| password | VARCHAR(255) | NOT NULL | 密码（哈希存储） |
| email | VARCHAR(100) | — | 邮箱 |
| status | SMALLINT | DEFAULT 1 | 0=禁用, 1=正常 |
| created_at | DATETIME | — | 创建时间 |

#### role（角色表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| name | VARCHAR(50) | NOT NULL | 角色名称 |
| code | VARCHAR(50) | UNIQUE, NOT NULL | 角色编码（程序判断用） |
| description | VARCHAR(255) | — | 角色描述 |
| created_at | DATETIME | — | 创建时间 |

#### permission（权限表）—— 树形结构

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| parent_id | BIGINT | FK → permission.id | 父级权限（NULL=顶级菜单） |
| name | VARCHAR(50) | NOT NULL | 权限名称 |
| code | VARCHAR(100) | UNIQUE | 权限编码 |
| type | SMALLINT | NOT NULL | 1=菜单, 2=按钮 |
| path | VARCHAR(200) | — | 前端路由 |
| icon | VARCHAR(50) | — | 图标 |
| sort | INT | DEFAULT 0 | 排序号 |
| status | SMALLINT | DEFAULT 1 | 0=禁用, 1=正常 |

#### file（文件资源表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| name | VARCHAR(200) | NOT NULL | 文件名 |
| path | VARCHAR(500) | — | 存储路径 |
| file_type | VARCHAR(50) | — | 文件类型（pdf/docx/xlsx等） |
| size | INT | DEFAULT 0 | 文件大小（字节） |
| owner_id | BIGINT | FK → user.id | 上传者 |
| role_can_read | VARCHAR(500) | — | 可读角色编码（逗号分隔） |
| role_can_write | VARCHAR(500) | — | 可写角色编码（逗号分隔） |
| role_can_delete | VARCHAR(500) | — | 可删除角色编码（逗号分隔） |
| created_at | DATETIME | — | 创建时间 |
| updated_at | DATETIME | — | 更新时间 |

#### user_role（用户-角色中间表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| user_id | BIGINT | FK → user.id | 用户ID |
| role_id | BIGINT | FK → role.id | 角色ID |
| created_at | DATETIME | — | 创建时间 |

> 唯一约束：`(user_id, role_id)`

#### role_permission（角色-权限中间表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| role_id | BIGINT | FK → role.id | 角色ID |
| permission_id | BIGINT | FK → permission.id | 权限ID |
| created_at | DATETIME | — | 创建时间 |

> 唯一约束：`(role_id, permission_id)`

---

## 权限矩阵

### 权限清单

| ID | 权限名称 | 权限编码 | 类型 | 所属模块 |
|----|----------|----------|------|----------|
| 1 | 仪表盘 | `dashboard` | 菜单 | 仪表盘 |
| 2 | 用户管理 | `user:page` | 菜单 | 用户管理 |
| 3 | 新增用户 | `user:create` | 按钮 | 用户管理 |
| 4 | 编辑用户 | `user:update` | 按钮 | 用户管理 |
| 5 | 删除用户 | `user:delete` | 按钮 | 用户管理 |
| 6 | 角色管理 | `role:page` | 菜单 | 角色管理 |
| 7 | 分配角色 | `role:assign` | 按钮 | 角色管理 |
| 8 | 内容管理 | `content:page` | 菜单 | 内容管理 |
| 9 | 发布内容 | `content:publish` | 按钮 | 内容管理 |
| 10 | 报表中心 | `report:page` | 菜单 | 报表中心 |
| 11 | 导出报表 | `report:export` | 按钮 | 报表中心 |

### 角色-权限对照表

| 权限 \ 角色 | 🔴 admin | 🔵 manager | 🟡 editor | ⚪ viewer | 🟣 hr | 🔴 finance |
|------------|:--------:|:----------:|:---------:|:---------:|:----:|:----------:|
| dashboard  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| user:page  | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| user:create| ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| user:update| ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| user:delete| ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| role:page  | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| role:assign| ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| content:page | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| content:publish | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| report:page | ✅ | ✅ | ❌ | ❌ | ❌ | ✅ |
| report:export | ✅ | ✅ | ❌ | ❌ | ❌ | ✅ |
| **合计** | **11** | **8** | **3** | **1** | **4** | **3** |

### 文件权限示例

| 文件名 | 可读角色 | 可写角色 | 可删角色 |
|--------|----------|----------|----------|
| 员工手册.pdf | 全部 | admin, hr | admin |
| 财务报表_2024Q4.xlsx | admin, manager, finance | admin, finance | admin, finance |
| 系统架构设计文档.docx | admin, manager, editor, viewer | admin, editor | admin |
| 员工薪资表_2025.xlsx | admin, manager, hr, finance | admin, hr | admin, hr |
| 市场推广方案.pptx | admin, manager, editor, viewer | admin, editor | admin, editor |

---

## 项目结构

```
RBAC系统设计/
├── app.py                      # Flask 应用入口（路由 + API）
├── config.py                   # 数据库连接配置
├── models.py                   # 数据模型（6张表 + 种子数据）
├── requirements.txt            # Python 依赖清单
│
├── templates/                  # Jinja2 模板
│   ├── index.html              # 登录页面
│   └── admin.html              # 后台管理界面（SPA）
│
├── static/                     # 静态资源
│   ├── css/
│   │   └── layui.css           # LayUI 样式（本地备份）
│   ├── font/                   # LayUI 图标字体
│   └── layui.js                # LayUI JS（本地备份）
│
├── .venv/                      # Python 虚拟环境（不纳入版本控制）
│
└── README.md                   # 项目文档（本文件）
```

---

## API 接口文档

> 除登录接口外，所有管理 API 均需登录态（Session Cookie），部分接口需指定权限。

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 登录页面 |
| POST | `/login` | 用户登录（form: username, password） |
| GET | `/logout` | 退出登录 |

### 仪表盘

| 方法 | 路径 | 鉴权 | 返回 |
|------|------|------|------|
| GET | `/api/dashboard` | 登录 | `{user_count, role_count, perm_count, file_count}` |

### 用户管理

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| GET | `/api/users` | `user:page` | 用户列表（含角色信息） |
| POST | `/api/users` | `user:create` | 新增用户 |
| PUT | `/api/users/<id>` | `user:update` | 编辑用户 |
| DELETE | `/api/users/<id>` | `user:delete` | 删除用户 |
| PUT | `/api/users/<id>/roles` | `role:assign` | 分配角色 |

**新增用户示例**：
```json
POST /api/users
Content-Type: application/json

{
  "username": "zhangsan",
  "password": "123456",
  "email": "zhangsan@example.com"
}
```

### 角色管理

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| GET | `/api/roles` | `role:page` | 角色列表（含权限信息） |
| POST | `/api/roles` | `role:assign` | 新增角色 |
| PUT | `/api/roles/<id>` | `role:assign` | 编辑角色 |
| DELETE | `/api/roles/<id>` | `role:assign` | 删除角色 |
| PUT | `/api/roles/<id>/permissions` | `role:assign` | 分配权限 |

**分配权限示例**：
```json
PUT /api/roles/1/permissions
Content-Type: application/json

{
  "permission_ids": [1, 2, 3, 4, 5]
}
```

### 权限查询

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| GET | `/api/permissions` | 登录 | 权限树（层级结构） |

### 文件资源管理

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| GET | `/api/files` | 登录 | 文件列表（按角色过滤） |
| POST | `/api/files` | 登录 | 新增文件 |
| PUT | `/api/files/<id>` | 登录 + 写权限 | 编辑文件 |
| DELETE | `/api/files/<id>` | 登录 + 删除权限 | 删除文件 |

### 辅助接口

| 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|
| GET | `/api/roles/all` | 登录 | 全部角色简单列表（供下拉框使用） |
| GET | `/api/current_user` | 登录 | 当前登录用户信息 |

### 通用返回格式

```json
{
  "code": 0,          // 0=成功, 1=业务错误, 401=未登录, 403=权限不足
  "msg": "操作成功",   // 提示信息
  "data": {}          // 返回数据（可选）
}
```

---

## 系统截图

> 📸 以下为系统各页面的截图占位，请替换为实际截图。

### 登录页面
```
┌─────────────────────────────────────────┐
│        （渐变紫色背景 + 粒子动画）         │
│                                         │
│          ┌─────────────────┐            │
│          │      🔐         │            │
│          │  RBAC 权限管理   │            │
│          │  系统            │            │
│          │                 │            │
│          │ [  用户名  ]    │            │
│          │ [  密  码  ]    │            │
│          │                 │            │
│          │ [ 登 录 系 统 ] │            │
│          │                 │            │
│          │ 📋 演示账号提示 │            │
│          └─────────────────┘            │
└─────────────────────────────────────────┘
```

### 仪表盘
```
┌──────────┬──────────┬──────────┬──────────┐
│ 👤 6     │ 🔑 6    │ 📁 5    │ 🛡️ 11  │
│ 系统用户  │ 角色数量  │ 文件资源  │ 权限项数  │
└──────────┴──────────┴──────────┴──────────┘
┌──────────────────────────────────────────┐
│ ℹ️ 当前登录信息                          │
├──────────────────────────────────────────┤
│ 用户名: admin                            │
│ 角色:   系统管理员 部门经理 ...            │
│ 权限:   dashboard user:page ...          │
└──────────────────────────────────────────┘
```

### 用户管理
```
┌──────────────────────────────────────────────┐
│ [+ 新增用户]                    [搜索___🔍]  │
├────┬────────┬────────┬────────┬──────┬──────┤
│ ID │ 用户名  │  邮箱   │  角色  │ 状态 │ 操作 │
├────┼────────┼────────┼────────┼──────┼──────┤
│ 1  │ admin  │ a@e..  │ 管理员  │ 正常 │编辑..│
│ 2  │ manager│ m@e..  │ 经理   │ 正常 │编辑..│
│ .. │  ...   │  ...   │  ...   │ ...  │ ...  │
└────┴────────┴────────┴────────┴──────┴──────┘
```

### 角色管理
```
┌──────────────────────────────────────────────────┐
│ [+ 新增角色]                                      │
├────┬────────┬──────┬────────┬──────────────┬─────┤
│ ID │ 角色名  │ 编码  │  描述   │   拥有权限    │ 操作│
├────┼────────┼──────┼────────┼──────────────┼─────┤
│ 1  │系统管理 │admin │ 全部.. │[仪表盘][用户]│编辑..│
│ 2  │部门经理 │manag.│ 管理.. │[仪表盘][用户]│编辑..│
└────┴────────┴──────┴────────┴──────────────┴─────┘
```

### 文件资源管理
```
┌──────────────────────────────────────────────────────────┐
│ [+ 新增文件]                                              │
├────┬──────────┬────┬──────┬──────┬──────┬──────┬─────────┤
│ ID │  文件名   │类型│ 大小  │上传者│可读..│可写..│  操作   │
├────┼──────────┼────┼──────┼──────┼──────┼──────┼─────────┤
│ 1  │员工手册.. │ 📄 │ 2 MB │admin │admin..│admin..│ 编辑 删除│
│ 2  │财务报表.. │ 📊 │500 KB│admin │admin..│admin..│ 编辑 删除│
└────┴──────────┴────┴──────┴──────┴──────┴──────┴─────────┘
```

---

## 常见问题

<details>
<summary><b>Q1: 启动报错 <code>ModuleNotFoundError: No module named 'flask'</code></b></summary>

**A:** 请确保已激活虚拟环境并安装依赖：
```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install flask flask-sqlalchemy pymysql
```
</details>

<details>
<summary><b>Q2: 连接数据库报错 <code>Can't connect to MySQL server</code></b></summary>

**A:** 检查以下项目：
1. 确保 MySQL 服务已启动
2. 检查 `config.py` 中的主机地址、端口、用户名、密码是否正确
3. 确保数据库 `rbac_db` 已创建
4. 检查防火墙是否放行 3306 端口
</details>

<details>
<summary><b>Q3: 页面角色名显示"未命名"或其他异常文字</b></summary>

**A:** 这是因为数据库中已有旧数据，`flask init-db` 不会覆盖已有数据。解决方式：
```bash
flask init-db --force   # 强制删除旧表并重建
```
</details>

<details>
<summary><b>Q4: 中文乱码问题</b></summary>

**A:** 请确保：
1. MySQL 数据库字符集为 `utf8mb4`
2. Windows 下启动时设置编码：`PYTHONIOENCODING=utf-8 python app.py`
3. 浏览器页面编码为 UTF-8
</details>

<details>
<summary><b>Q5: 如何添加新的权限？</b></summary>

**A:** 在 `models.py` 的 `init_seed_data()` 函数中的 `perms_data` 列表添加新权限条目，然后运行 `flask init-db --force` 重建数据。同时需要在 `role_perm_map` 中为相关角色分配该权限。
</details>

<details>
<summary><b>Q6: 文件上传功能在哪里？</b></summary>

**A:** 本系统为课程设计演示，文件管理采用**元信息管理模式**。文件的实际存储路径为虚拟路径（`path` 字段），新增文件时只记录文件元信息（名称、类型、大小）。如需真实文件上传功能，可参考"待完善功能"进行扩展。
</details>

---

## 课程要求对照

| # | 课程要求 | 完成状态 | 实现位置 |
|---|----------|:--------:|----------|
| 1 | 支持不少于6个角色 | ✅ | [models.py:126-136](models.py) — 6个预置角色 |
| 2 | 数据库定义文件访问控制 | ✅ | [models.py:134-182](models.py) — File 模型含读/写/删权限 |
| 3 | 资源管理器Web端 | ✅ | [admin.html](templates/admin.html) — 文件资源管理模块 |
| 4 | 用户管理界面 | ✅ | [admin.html](templates/admin.html) — 用户 CRUD + 分配角色 |
| 5 | 角色管理界面 | ✅ | [admin.html](templates/admin.html) — 角色 CRUD + 分配权限树 |
| 6 | 登录界面美化 | ✅ | [index.html](templates/index.html) — 渐变背景 + 粒子动画 |
| 7 | 后台界面美化 | ✅ | [admin.html](templates/admin.html) — 侧边栏+面包屑+提示 |

---

## 待完善功能

以下是可作为后续迭代方向的功能建议：

- [ ] **真实文件上传/下载** — 集成 Flask-Uploads 实现文件存储与检索
- [ ] **操作日志审计** — 记录用户的关键操作（登录、增删改等）
- [ ] **密码强度验证** — 前端 + 后端双重密码复杂度校验
- [ ] **JWT Token 认证** — 替代 Session，支持无状态 API 调用
- [ ] **多级权限继承** — 部门级数据隔离（用户只能看到本部门数据）
- [ ] **权限缓存优化** — Redis 缓存用户权限，减少数据库查询
- [ ] **CSRF 防护** — 集成 Flask-WTF 的 CSRF 保护
- [ ] **RESTful 分页** — 大数量场景下的服务端分页与排序
- [ ] **Docker 部署** — 提供 Dockerfile 和 docker-compose.yml
- [ ] **单元测试** — 补充 pytest 测试用例覆盖核心逻辑

---

## 许可证

本项目仅用于 **教育学习与课程设计** 目的。

```
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files...
```

---

<p align="center">
  <b>🔐 RBAC 权限管理系统</b><br>
  <sub>软件安全课程设计 · 基于角色的访问控制</sub><br><br>
  <sub>Made with ❤️ by Student</sub>
</p>
