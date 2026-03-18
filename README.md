
# SSH Key Manager

🚀 一键生成、部署、管理SSH密钥的神器！

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

## 为什么需要这个工具？

😫 **痛点场景：**
- 每次配新服务器都要搜 `ssh-keygen` 参数
- 管理100台服务器，27个 `id_rsa` 文件，不知道哪个对应哪个
- 公司要求90天换密钥，直接摆烂了
- Mac重装系统忘了备份密钥，看着100多台服务器欲哭无泪

✨ **这个工具帮你解决：**
- ✅ 一键生成SSH密钥，再也不用记参数
- ✅ 批量管理密钥，支持备注和标签
- ✅ 一键部署到远程服务器
- ✅ 加密备份，再也不怕丢密钥
- ✅ 密钥轮换，轻松满足安全要求

## 快速开始

### 安装依赖

```bash
pip install click cryptography
```

### 使用方法

```bash
# 生成一个新密钥
python scripts/ssh-key-manager.py generate --name my-server --comment "My production server" --tags production

# 列出所有密钥
python scripts/ssh-key-manager.py list

# 部署密钥到远程服务器
python scripts/ssh-key-manager.py deploy --name my-server --host user@example.com

# 备份密钥（加密）
python scripts/ssh-key-manager.py backup --name my-server

# 从备份恢复
python scripts/ssh-key-manager.py restore --file my-server-20260318-120000.enc
```

## 功能特性

| 功能 | 描述 |
|------|------|
| **密钥生成** | 支持 Ed25519（推荐）和 RSA，一键生成 |
| **批量管理** | 密钥备注、标签，轻松管理几十上百个密钥 |
| **一键部署** | 封装 `ssh-copy-id`，一键部署到远程服务器 |
| **加密备份** | Fernet加密备份，安全可靠 |
| **密钥轮换** | （计划中）安全的密钥轮换流程 |
| **多设备同步** | （计划中）密钥在多设备间同步 |

## 命令参考

### `generate` - 生成密钥

```bash
python scripts/ssh-key-manager.py generate \
  --name my-server \
  --comment "Production server" \
  --tags production --tags vps
```

### `list` - 列出密钥

```bash
python scripts/ssh-key-manager.py list
python scripts/ssh-key-manager.py list --tags production
```

### `deploy` - 部署密钥

```bash
python scripts/ssh-key-manager.py deploy --name my-server --host user@example.com --port 22
```

### `edit` - 编辑密钥信息

```bash
python scripts/ssh-key-manager.py edit --name my-server --comment "Updated comment" --add-tag important
```

### `backup` - 备份密钥

```bash
python scripts/ssh-key-manager.py backup --name my-server --output ~/backups/
```

### `restore` - 恢复密钥

```bash
python scripts/ssh-key-manager.py restore --file ~/backups/my-server-20260318-120000.enc --force
```

## 目录结构

```
ssh-key-manager/
├── README.md              # 本文件
├── SKILL.md               # OpenClaw技能说明
├── _meta.json             # 技能元数据
├── scripts/               # 脚本目录
│   ├── ssh-key-manager.py # 主程序
│   ├── requirements.txt   # Python依赖
│   ├── key_generator.py   # 密钥生成模块
│   ├── key_deploy.py      # 密钥部署模块
│   ├── key_rotate.py      # 密钥轮换模块
│   └── key_backup.py      # 密钥备份模块
└── references/            # 参考文档
    ├── quickstart.md      # 快速上手指南
    ├── commands.md        # 完整命令参考
    ├── examples.md        # 使用示例
    ├── troubleshooting.md # 故障排查
    ├── ssh-best-practices.md # SSH最佳实践
    └── paramiko-guide.md  # Paramiko使用指南
```

## 技术栈

- **Python 3.7+** - 主要开发语言
- **Click** - 命令行界面框架
- **cryptography** - 加密库（Fernet加密）
- **OpenSSH** - 底层使用系统ssh-keygen/ssh-copy-id

## 常见问题

### Q: 支持Windows吗？
A: 目前主要支持Linux和macOS，Windows理论上可以用WSL。

### Q: 密钥存在哪里？
A: 密钥文件存储在 `~/.ssh/`，配置文件在 `~/.ssh/key-manager.json`。

### Q: 备份安全吗？
A: 使用Fernet（AES-128-CBC + HMAC-SHA256）加密，密码由你自己设置。

## 贡献指南

欢迎提交Issue和Pull Request！

## 路线图

- [ ] v0.2.0 - 密钥轮换功能
- [ ] v0.3.0 - 多设备同步
- [ ] v0.4.0 - Web UI界面
- [ ] v1.0.0 - 稳定版发布

## 许可证

MIT License - 详见 LICENSE 文件

## 联系方式

- GitHub: https://github.com/yourusername/ssh-key-manager
- 问题反馈: https://github.com/yourusername/ssh-key-manager/issues

---

**如果这个工具帮到了你，别忘了给个 Star ⭐**

