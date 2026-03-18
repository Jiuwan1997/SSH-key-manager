# SSH Key Manager 技能

## 概述

SSH密钥一键生成、部署、管理、轮换、备份工具。使用 Python + paramiko + cryptography 实现安全的SSH密钥全生命周期管理。

## 技能信息

- **技能名称**: ssh-key-manager
- **版本**: 0.1.0
- **技术栈**: Python 3, paramiko, cryptography
- **主要功能**:
  - 密钥生成 (RSA/Ed25519)
  - 公钥部署到远程主机
  - 密钥轮换
  - 密钥备份与恢复
  - 密钥权限检查与修复
  - 远程主机SSH配置管理

## 目录结构

```
ssh-key-manager/
├── SKILL.md           # 技能说明文档
├── _meta.json         # 技能元数据
├── scripts/            # 主要脚本目录
│   ├── ssh_key_manager.py  # 主程序入口
│   ├── key_generator.py     # 密钥生成模块
│   ├── key_deploy.py        # 密钥部署模块
│   ├── key_rotate.py        # 密钥轮换模块
│   └── key_backup.py        # 密钥备份模块
└── references/         # 参考文档
    ├── ssh-best-practices.md  # SSH最佳实践
    └── paramiko-guide.md      # Paramiko使用指南
```

## 使用前准备

### 依赖安装

```bash
pip install paramiko cryptography
```

### 配置要求

- Python 3.7+
- 本地主机需要有 SSH 客户端
- 远程主机需要启用 SSH 服务

## 主要功能

### 1. 生成SSH密钥

使用 `scripts/key_generator.py` 生成新的SSH密钥对：

```bash
python scripts/key_generator.py --type ed25519 --name my_key --comment "user@host"
```

**参数说明：**
- `--type`: 密钥类型，支持 `rsa` 和 `ed25519`（推荐）
- `--name`: 密钥文件名
- `--comment`: 密钥注释
- `--bits`: RSA密钥位数（默认 4096）
- `--overwrite`: 是否覆盖已存在的密钥

### 2. 部署公钥到远程主机

使用 `scripts/key_deploy.py` 将公钥部署到远程主机：

```bash
python scripts/key_deploy.py --key ~/.ssh/id_ed25519.pub --host user@remote-host
```

**参数说明：**
- `--key`: 公钥文件路径
- `--host`: 远程主机地址（格式：user@host）
- `--port`: SSH端口（默认 22）
- `--password`: 密码（可选，推荐使用SSH密钥认证）

### 3. 密钥轮换

使用 `scripts/key_rotate.py` 进行密钥轮换：

```bash
python scripts/key_rotate.py --old-key ~/.ssh/id_ed25519 --new-key ~/.ssh/id_ed25519_new --hosts host1,host2
```

**参数说明：**
- `--old-key`: 旧密钥路径
- `--new-key`: 新密钥路径
- `--hosts`: 远程主机列表（逗号分隔）
- `--backup-old`: 是否备份旧密钥

### 4. 密钥备份

使用 `scripts/key_backup.py` 备份密钥：

```bash
python scripts/key_backup.py --key ~/.ssh/id_ed25519 --output /backup/ssh_keys/
```

**参数说明：**
- `--key`: 要备份的密钥路径
- `--output`: 备份输出目录
- `--encrypt`: 是否加密备份（需要密码）
- `--compress`: 是否压缩备份

## 安全最佳实践

1. **使用 Ed25519 密钥**: 比 RSA 更安全、更快速
2. **设置强密码**: 为私钥设置密码保护
3. **定期轮换**: 建议每 90 天轮换一次密钥
4. **最小权限**: 确保私钥权限为 600
5. **安全备份**: 加密备份密钥并安全存储

## 故障排查

### 权限问题

如果遇到权限错误，确保：
- 私钥权限：`chmod 600 ~/.ssh/id_*`
- 公钥权限：`chmod 644 ~/.ssh/id_*.pub`
- .ssh 目录权限：`chmod 700 ~/.ssh`

### 连接问题

检查：
- 远程主机 SSH 服务是否运行
- 防火墙是否允许 SSH 端口
- 使用 `-v` 参数查看详细调试信息

## 更新日志

### v0.1.0
- 初始版本发布
- 支持基本的密钥生成、部署、轮换和备份功能

## 许可证

MIT License
