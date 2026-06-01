# ERP 进销存系统

基于 Vue 3 + FastAPI + SQLite 的轻量级 B/S 架构进销存管理系统，支持桌面端浏览器、移动端浏览器和微信小程序三端访问。

## 技术栈

| 层级 | 技术 |
|------|------|
| Web 前端 | Vue 3 + TypeScript + Vite + Ant Design Vue 4 |
| 小程序端 | uni-app + Vue 3 + TypeScript |
| 后端 | Python FastAPI + SQLAlchemy 2.0 |
| 数据库 | SQLite（可切换 PostgreSQL） |
| 部署 | Docker Compose / 单进程 |

## 功能模块

- **首页看板** — 库存概览、预警提醒
- **主数据管理** — 物料、供应商、客户、仓库
- **BOM 管理** — 成品物料清单维护
- **采购入库** — 采购订单 → 入库确认 → 库存增加
- **生产领料** — 生产工单 → 领料确认 → 库存扣减
- **库存管理** — 原材料/成品库存查询、变动流水
- **发货管理** — 发货单 → 确认发货 → 库存扣减
- **用户管理** — JWT 认证、角色权限、微信登录

## 系统架构

```
┌──────────────────────────────────────────────────┐
│                    客户端                         │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐  │
│  │ 桌面浏览器 │  │ 移动浏览器 │  │ 微信小程序     │  │
│  │ (Vue 3)  │  │ (响应式)  │  │ (uni-app)     │  │
│  └────┬─────┘  └────┬─────┘  └──────┬────────┘  │
│       │              │               │           │
└───────┼──────────────┼───────────────┼───────────┘
        │              │               │
        └──────────────┼───────────────┘
                       │ REST API (HTTPS)
              ┌────────▼────────┐
              │   Nginx (SSL)   │
              └────────┬────────┘
              ┌────────▼────────┐
              │  FastAPI 后端    │
              │  ┌────────────┐ │
              │  │ JWT 认证    │ │
              │  │ 业务逻辑    │ │
              │  │ SQLAlchemy  │ │
              │  └────────────┘ │
              └────────┬────────┘
              ┌────────▼────────┐
              │  SQLite 数据库   │
              └─────────────────┘
```

## 快速开始

### 方式一：本地开发

**后端**

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

后端启动后访问 http://localhost:8000/docs 查看 API 文档。

**Web 前端**

```bash
cd frontend
npm install
npm run dev
```

前端启动后访问 http://localhost:5173，开发模式下 API 请求会自动代理到后端。

**小程序端**

```bash
cd miniapp
npm install
npm run dev:mp-weixin
```

编译完成后用微信开发者工具打开 `miniapp/dist/dev/mp-weixin` 目录。

### 方式二：Docker Compose 部署

```bash
# 1. 将 SSL 证书放入 ssl/ 目录（cert.pem + key.pem）
# 2. 配置微信小程序参数
export WX_APPID=your_appid
export WX_SECRET=your_secret

# 3. 启动
docker-compose up -d --build
```

部署完成后：
- Web 端访问 https://your-domain.com
- 小程序端在微信开发者工具中配置 API 域名为 https://your-domain.com

## 默认账号

首次登录时系统自动创建管理员账号：

- 用户名：`admin`
- 密码：`admin123`

> 请在生产环境中及时修改密码。

小程序端首次使用微信登录会自动注册为普通用户，管理员可在 Web 端管理用户权限。

## 项目结构

```
ERP/
├── backend/                  # 后端 FastAPI
│   ├── app/
│   │   ├── main.py           # 应用入口
│   │   ├── config.py         # 配置（含微信 AppID/Secret）
│   │   ├── database.py       # 数据库引擎
│   │   ├── models/           # ORM 模型
│   │   ├── schemas/          # Pydantic 模型
│   │   ├── api/              # API 路由
│   │   │   └── auth.py       # 含 /wx-login 微信登录端点
│   │   ├── services/         # 业务逻辑
│   │   └── utils/            # 工具函数
│   ├── alembic/              # 数据库迁移
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # Web 前端 Vue 3
│   ├── src/
│   │   ├── api/              # API 接口
│   │   ├── layouts/          # 响应式布局
│   │   ├── router/           # 路由配置
│   │   ├── stores/           # 状态管理
│   │   └── views/            # 页面组件
│   ├── nginx.conf            # Nginx 配置（含 SSL）
│   ├── package.json
│   └── Dockerfile
├── miniapp/                  # 微信小程序端 uni-app
│   ├── src/
│   │   ├── api/              # API 接口（复用同一后端）
│   │   ├── pages/            # 小程序页面
│   │   │   ├── login/        # 微信登录
│   │   │   ├── dashboard/    # 首页看板
│   │   │   ├── inventory/    # 库存查询
│   │   │   ├── purchase/     # 采购入库
│   │   │   ├── shipping/     # 发货管理
│   │   │   ├── production/   # 生产领料
│   │   │   ├── bom/          # BOM管理
│   │   │   └── master-data/  # 主数据
│   │   ├── utils/request.ts  # uni.request 封装
│   │   └── pages.json        # 页面路由 + TabBar
│   └── package.json
├── ssl/                      # SSL 证书目录
├── docker-compose.yml
└── README.md
```

## 微信小程序接入指南

### 1. 注册小程序

在 [微信公众平台](https://mp.weixin.qq.com/) 注册小程序账号，获取 AppID 和 AppSecret。

### 2. 配置后端

在 `backend/.env` 中填入：

```env
WX_APPID=你的小程序AppID
WX_SECRET=你的小程序AppSecret
```

### 3. 配置合法域名

在微信公众平台 → 开发管理 → 服务器域名中，将你的 API 域名添加为 **request 合法域名**：

```
https://your-domain.com
```

### 4. 修改小程序 API 地址

编辑 `miniapp/src/utils/request.ts`，将 `BASE_URL` 改为你的域名：

```typescript
const BASE_URL = 'https://your-domain.com/api'
```

### 5. 编译与上传

```bash
cd miniapp
npm run build:mp-weixin
```

用微信开发者工具打开 `miniapp/dist/build/mp-weixin`，预览和上传。

### 6. 替换 TabBar 图标

将 `miniapp/src/static/` 下的占位图标替换为正式的 PNG 图标（建议 81x81px）。

## 生产部署注意事项

1. 修改 `backend/.env` 中的 `SECRET_KEY` 为随机字符串
2. 修改默认管理员密码
3. 如需更强的数据库，修改 `DATABASE_URL` 切换到 PostgreSQL
4. 前端构建后可直接由 Nginx 或 FastAPI StaticFiles 托管
5. **微信小程序要求 HTTPS**：需要域名 + SSL 证书 + ICP 备案
6. 将 SSL 证书（cert.pem / key.pem）放入项目根目录 `ssl/` 文件夹
