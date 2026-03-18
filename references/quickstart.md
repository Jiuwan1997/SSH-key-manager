# SSH密钥管理工具 - 快速上手指南

## 目录

- [什么是SSH密钥管理工具](#什么是ssh密钥管理工具)
- [安装](#安装)
- [10分钟快速上手](#10分钟快速上手)
- [核心概念](#核心概念)

---

## 什么是SSH密钥管理工具

SSH密钥管理工具是一个简化SSH密钥生成、分发、轮换和备份的命令行工具。它帮你：

- 🔑 一键生成安全的SSH密钥对
- 📦 轻松管理多个密钥
- 🔄 安全地轮换旧密钥
- 💾 自动备份重要密钥
- 🚀 快速部署公钥到远程服务器

---

## 安装

### 系统要求

- Linux/macOS (Windows WSL2)
- OpenSSH 7.0+
- Python 3.8+ (如果使用Python版本)

### 快速安装

```bash
# 方式1：使用curl安装
curl -sSL https://example.com/install.sh | bash

# 方式2：使用pip安装（Python版本）
pip install ssh-key-manager

# 方式3：从源码编译
git clone https://github.com/example/ssh-key-manager.git
cd ssh-key-manager
make install
```

### 验证安装

```bash
sshkm --version
```

如果看到版本号，说明安装成功！

---

## 10分钟快速上手

### 第一步：生成你的第一个密钥对

```bash
# 生成一个默认的RSA密钥对
sshkm generate

# 或者生成一个更安全的Ed25519密钥
sshkm generate --type ed25519 --name my-first-key
```

你会看到类似输出：

```
✅ 密钥对生成成功！
📁 私钥: ~/.ssh/my-first-key
📁 公钥: ~/.ssh/my-first-key.pub
🔒 指纹: SHA256:xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 第二步：列出所有密钥

```bash
sshkm list
```

输出示例：

```
┌─────────────────┬─────────┬──────────────┬─────────┐
│ 名称            │ 类型    │ 指纹         │ 状态    │
├─────────────────┼─────────┼──────────────┼─────────┤
│ my-first-key    │ ed25519 │ SHA256:xxxxx │ ✅ 活跃 │
│ id_rsa          │ rsa     │ SHA256:yyyyy │ ✅ 活跃 │
└─────────────────┴─────────┴──────────────┴─────────┘
```

### 第三步：部署公钥到服务器

```bash
# 将公钥添加到远程服务器
sshkm deploy --key my-first-key --host user@server.com

# 或者使用简写
sshkm deploy my-first-key user@server.com
```

### 第四步：测试连接

```bash
# 使用新密钥连接服务器
sshkm connect my-first-key user@server.com
```

恭喜！你已经完成了基本的SSH密钥管理！🎉

---

## 核心概念

### 密钥对

每个SSH密钥对包含：
- **私钥**（Private Key）：保存在本地，保密！
- **公钥**（Public Key）：分发给服务器，公开。

### 密钥类型

| 类型 | 安全性 | 性能 | 推荐场景 |
|------|--------|------|----------|
| Ed25519 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 现代服务器 |
| RSA 4096 | ⭐⭐⭐⭐ | ⭐⭐⭐ | 兼容性要求 |
| ECDSA | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 特定环境 |

**推荐：优先使用 Ed25519**

### 密钥生命周期

```
生成 → 部署 → 使用 → 轮换 → 备份 → （可选）撤销
```

---

## 下一步

- 阅读 [完整命令参考](./commands.md) 了解所有命令
- 查看 [使用示例](./examples.md) 学习常见场景
- 如果遇到问题，参考 [故障排查指南](./troubleshooting.md)

---

## 获取帮助

```bash
# 查看帮助
sshkm --help

# 查看特定命令的帮助
sshkm generate --help
```

有问题？查看 [故障排查](./troubleshooting.md) 或提交 Issue！
