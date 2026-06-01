# 极空间 NAS 部署指南

本指南介绍如何将 ERP 进销存系统部署到极空间 NAS 上，实现局域网内随时访问。

---

## 前提条件

- 极空间 NAS 已开启 **Docker** 功能（Z4S / Z4 Pro / Z2 Pro 等支持 Docker 的机型）
- 极空间 NAS 已开启 **SSH** 功能
- 一台与 NAS 同局域网的电脑，用于操作

---

## 第一步：开启极空间 SSH

1. 打开极空间 APP 或 Web 管理界面
2. 进入 **系统设置 → 远程协助/SSH**
3. 阅读安全提示，输入极空间的**账号和密码**，点击"开启"
4. 开启后建议勾选 **"仅限局域网访问"** 和 **"长时间不操作自动断开连接"**
5. 记录页面显示的 **SSH 端口号**（极空间使用 10000 以上的自定义端口，不是 22）
6. 记录 NAS 的局域网 IP 地址（如 `192.168.1.100`）

### 连接 SSH

推荐使用 **FinalShell**（Windows）、PuTTY 或 XShell 连接：

- 主机：NAS 局域网 IP（如 `192.168.1.100`）
- 端口：极空间显示的自定义端口（如 `10022`，不是 22）
- 用户名/密码：极空间的账号密码

连接成功后切换到 root 用户（部署 Docker 需要）：

```bash
sudo -i
# 输入密码（输入时屏幕不显示字符，这是正常现象，输完回车即可）
```

---

## 第二步：了解极空间路径结构

极空间的文件存储路径格式为：

```
/tmp/zfsv3/<磁盘类型>/<用户ID>/data/
```

| 磁盘类型 | 路径标识 | 示例 |
|----------|---------|------|
| 机械硬盘 | `sata` + 编号 | `/tmp/zfsv3/sata14/185xxxxxxxx/data/` |
| 固态硬盘 | `nvme` + 编号 | `/tmp/zfsv3/nvme13/185xxxxxxxx/data/` |

> 其中 `185xxxxxxxx` 是你的极空间用户 ID（手机号）。

SSH 登录后，可以用以下命令确认你的实际路径：

```bash
ls /tmp/zfsv3/
# 查看磁盘类型（sata 或 nvme）

ls /tmp/zfsv3/sata*/
# 查看用户 ID 目录
```

后续文档中用 `<NAS存储路径>` 代替你的实际路径，例如 `/tmp/zfsv3/sata14/185xxxxxxxx/data`。

---

## 第三步：上传项目文件

### 方式 A：通过 SMB 共享文件夹（推荐）

1. 在电脑资源管理器地址栏输入 `\\NAS的IP地址`（如 `\\192.168.1.100`）
2. 在共享文件夹中创建目录：`Docker/erp`
3. 将整个 ERP 项目文件复制进去

通过 SMB 上传的文件在 SSH 中的路径为：

```
<NAS存储路径>/Docker/erp/
```

### 方式 B：通过 SCP 命令

```bash
# 注意端口号要和极空间 SSH 端口一致
scp -P 10022 -r ./ERP root@192.168.1.100:<NAS存储路径>/Docker/erp
```

---

## 第四步：配置环境变量

SSH 登录 NAS 后，进入项目目录：

```bash
cd <NAS存储路径>/Docker/erp
# 例如: cd /tmp/zfsv3/sata14/185xxxxxxxx/data/Docker/erp
```

从模板创建环境配置文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```bash
vi .env
```

**必须修改的配置：**

```ini
# 改为一个随机字符串，用于 JWT 加密，可以用以下命令生成：
# openssl rand -hex 32
SECRET_KEY=你的随机密钥

# 生产环境设为 false
DEBUG=false

# 端口配置（极空间管理界面占用了 80/443，8080 也常被其他服务占用）
HTTP_PORT=9080
HTTPS_PORT=9443
```

---

## 第四步：配置 Docker 镜像加速（推荐）

国内网络环境下拉取 Docker 镜像可能较慢，建议配置加速源。

在极空间 Docker 管理界面中：
1. 进入 **Docker → 设置 → 镜像加速**
2. 添加加速地址，如：
   - `https://docker.1ms.run`
   - `https://docker.xuanyuan.me`

---

## 第五步：构建并启动服务

### 方式 A：通过 SSH 命令行（推荐）

```bash
cd <NAS存储路径>/Docker/erp

# 构建镜像并启动（首次需要较长时间下载和编译）
docker compose up -d --build

# 查看运行状态
docker compose ps

# 查看日志
docker compose logs -f
```

### 方式 B：通过极空间 Docker Compose 界面

1. 打开极空间管理界面 → **Docker → Compose**
2. 点击 **新增**，选择导入 yml 文件
3. 选择上传的 `docker-compose.yml`
4. 确认配置后启动

> 注意：通过界面导入可能需要手动设置环境变量和路径映射，命令行方式更可靠。

---

## 第六步：访问系统

启动成功后，在局域网内任意设备的浏览器中访问：

| 协议 | 地址 | 说明 |
|------|------|------|
| HTTP | `http://192.168.1.100:9080` | 局域网推荐，无需证书 |
| HTTPS | `https://192.168.1.100:9443` | 自签名证书，浏览器会提示不安全 |

> 将 `192.168.1.100` 替换为你的 NAS 实际 IP 地址。

首次访问需要注册管理员账号。

---

## 日常管理

### 查看服务状态

```bash
docker compose ps
```

### 查看日志

```bash
# 查看所有服务日志
docker compose logs -f

# 只看后端日志
docker compose logs -f backend
```

### 停止服务

```bash
docker compose down
```

### 更新部署

当代码更新后：

```bash
# 重新构建并启动
docker compose up -d --build
```

### 数据备份

数据库文件存储在项目目录的 `data/erp.db`，备份该文件即可：

```bash
cp data/erp.db data/erp.db.backup.$(date +%Y%m%d)
```

建议在极空间文件管理中对 `data` 目录设置定期备份任务。

---

## 外网访问（可选）

如需从外网访问，有以下方案：

### 方案 1：极空间远程访问

极空间自带远程访问功能，但仅能访问 NAS 管理界面，无法直接转发 Docker 容器端口。

### 方案 2：DDNS + 端口转发

1. 在路由器中设置端口转发：外网端口 → NAS IP:9080
2. 配置 DDNS 域名指向家庭公网 IP
3. 通过 `http://你的域名:外网端口` 访问

### 方案 3：内网穿透

使用 frp、cpolar 等工具：

```bash
# 在 NAS 上运行 frpc 容器，将 9080 端口穿透到公网
docker run -d --name frpc \
  -v <NAS存储路径>/Docker/frpc/frpc.toml:/etc/frp/frpc.toml \
  --network host \
  snowdreamtech/frpc
```

> 外网访问建议配置 SSL 证书（将证书文件放入 `ssl/` 目录，使用 8443 端口）。

---

## 常见问题

### Q: 极空间文件管理器中看不到 `.env` 文件？

这是正常现象。以 `.` 开头的文件（如 `.env`、`.env.example`）在 Linux 中是隐藏文件，极空间文件管理器默认不显示。

通过 SSH 可以正常操作：

```bash
ls -a          # 列出所有文件（含隐藏文件）
cat .env       # 查看 .env 内容
vi .env        # 编辑 .env
```

如果你是通过 SMB 上传项目文件的，`.env.example` 同样会被隐藏。请在 SSH 中执行 `cp .env.example .env` 来创建配置文件。

> Windows 资源管理器通过 SMB 访问时，可在"查看"选项中勾选"显示隐藏的项目"来查看这些文件。

### Q: 端口冲突怎么办？

修改 `.env` 文件中的端口号：

```ini
HTTP_PORT=9180
HTTPS_PORT=9543
```

然后重启：`docker compose up -d`

### Q: 构建镜像时下载依赖很慢？

1. 确认已配置 Docker 镜像加速
2. npm 可在 `frontend/Dockerfile` 中添加淘宝源：
   ```dockerfile
   RUN npm config set registry https://registry.npmmirror.com && npm install
   ```
3. pip 可在 `backend/Dockerfile` 中添加清华源：
   ```dockerfile
   RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

### Q: 容器启动失败？

```bash
# 查看详细错误日志
docker compose logs backend
docker compose logs frontend
```

### Q: 如何重置数据？

```bash
docker compose down
rm -f data/erp.db
docker compose up -d
```

首次启动会自动创建空数据库。

### Q: NAS 重启后服务会自动恢复吗？

会的。`docker-compose.yml` 中配置了 `restart: unless-stopped`，NAS 重启后 Docker 会自动拉起容器。

---

## 系统资源参考

| 项目 | 预估占用 |
|------|---------|
| 磁盘空间（镜像） | ~500MB |
| 磁盘空间（数据） | 取决于业务量，初始 <1MB |
| 内存占用 | ~200-400MB |
| CPU 占用 | 极低（空闲时 <1%） |
