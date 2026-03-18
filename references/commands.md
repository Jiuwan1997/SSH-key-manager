# SSH密钥管理工具 - 完整命令参考

## 目录

- [命令概览](#命令概览)
- [核心命令](#核心命令)
- [配置命令](#配置命令)
- [高级命令](#高级命令)

---

## 命令概览

```
sshkm [命令] [选项] [参数]
```

### 可用命令

| 命令 | 描述 |
|------|------|
| `generate` | 生成新的SSH密钥对 |
| `list` | 列出所有密钥 |
| `show` | 显示密钥详情 |
| `deploy` | 部署公钥到远程服务器 |
| `connect` | 使用指定密钥连接服务器 |
| `rotate` | 轮换密钥 |
| `backup` | 备份密钥 |
| `restore` | 恢复密钥 |
| `delete` | 删除密钥 |
| `config` | 配置管理 |
| `doctor` | 系统诊断 |

---

## 核心命令

### 1. generate - 生成密钥对

生成新的SSH密钥对。

#### 语法

```bash
sshkm generate [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--name` | `-n` | 密钥名称 | `id_<type>` |
| `--type` | `-t` | 密钥类型 | `ed25519` |
| `--bits` | `-b` | 密钥位数 | 类型相关 |
| `--comment` | `-c` | 密钥注释 | `user@host` |
| `--passphrase` | `-p` | 密码短语 | 交互式输入 |
| `--no-passphrase` | | 不设置密码 | `false` |
| `--overwrite` | `-o` | 覆盖已存在的密钥 | `false` |

#### 示例

```bash
# 生成默认的Ed25519密钥
sshkm generate

# 生成带名称的RSA密钥
sshkm generate --name my-server-key --type rsa --bits 4096

# 生成不带密码的密钥（不推荐生产环境）
sshkm generate --name temp-key --no-passphrase

# 生成带自定义注释的密钥
sshkm generate --name work-key --comment "dev@company.com"
```

#### 输出示例

```
🔑 正在生成 ed25519 密钥对...
   名称: my-new-key
   注释: user@localhost
   位置: ~/.ssh/

✅ 密钥对生成成功！

📁 私钥: ~/.ssh/my-new-key
   权限: 0600 ✅
   大小: 464 bytes

📁 公钥: ~/.ssh/my-new-key.pub
   权限: 0644 ✅
   大小: 109 bytes

🔒 指纹: SHA256:aBcDeFgHiJkLmNoPqRsTuVwXyZ1234567890
📋 随机数: user@localhost (2024-01-15)
```

---

### 2. list - 列出密钥

列出所有管理的SSH密钥。

#### 语法

```bash
sshkm list [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--all` | `-a` | 显示所有密钥（包括非活动的） | `false` |
| `--long` | `-l` | 显示详细信息 | `false` |
| `--filter` | `-f` | 按类型过滤密钥 | - |

#### 示例

```bash
# 简单列表
sshkm list

# 详细列表
sshkm list --long

# 只显示RSA密钥
sshkm list --filter rsa

# 显示所有密钥（包括已删除标记的）
sshkm list --all
```

#### 输出示例

**简洁模式：**
```
📋 SSH密钥列表 (3个活跃)
┌──────────────┬─────────┬─────────────────┬─────────┐
│ 名称         │ 类型    │ 指纹            │ 状态    │
├──────────────┼─────────┼─────────────────┼─────────┤
│ id_ed25519   │ ed25519 │ SHA256:abc...   │ ✅ 活跃 │
│ server-key   │ rsa     │ SHA256:def...   │ ✅ 活跃 │
│ work-key     │ ed25519 │ SHA256:ghi...   │ ✅ 活跃 │
└──────────────┴─────────┴─────────────────┴─────────┘
```

**详细模式：**
```
📋 SSH密钥详细列表
┌──────────────┬─────────┬──────────────┬─────────┬──────────────┬──────────────┐
│ 名称         │ 类型    │ 位数         │ 状态    │ 创建时间     │ 最后使用     │
├──────────────┼─────────┼──────────────┼─────────┼──────────────┼──────────────┤
│ id_ed25519   │ ed25519 │ 256          │ ✅ 活跃 │ 2024-01-01   │ 2024-01-15   │
│ server-key   │ rsa     │ 4096         │ ✅ 活跃 │ 2023-12-01   │ 2024-01-10   │
│ work-key     │ ed25519 │ 256          │ ✅ 活跃 │ 2024-01-10   │ 2024-01-14   │
└──────────────┴─────────┴──────────────┴─────────┴──────────────┴──────────────┘
```

---

### 3. show - 显示密钥详情

显示指定密钥的详细信息。

#### 语法

```bash
sshkm show <密钥名称> [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--public` | `-p` | 只显示公钥 | `false` |
| `--private` | | 显示私钥（谨慎使用） | `false` |
| `--qr` | `-q` | 显示公钥二维码 | `false` |

#### 示例

```bash
# 显示密钥详情
sshkm show my-key

# 只显示公钥
sshkm show my-key --public

# 显示公钥二维码（方便手机扫描）
sshkm show my-key --qr
```

#### 输出示例

```
🔍 密钥详情: my-key

📋 基本信息
   名称: my-key
   类型: ed25519
   位数: 256
   状态: ✅ 活跃
   创建: 2024-01-10 14:30:00
   修改: 2024-01-10 14:30:00

🔒 安全信息
   指纹: SHA256:aBcDeFgHiJkLmNoPqRsTuVwXyZ1234567890
   随机数: user@localhost
   权限: 0600 ✅

📁 文件位置
   私钥: ~/.ssh/my-key
   公钥: ~/.ssh/my-key.pub

📝 公钥内容
   ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI... user@localhost
```

---

### 4. deploy - 部署公钥

将公钥部署到远程服务器。

#### 语法

```bash
sshkm deploy [密钥名称] <主机> [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--key` | `-k` | 指定密钥名称 | 默认密钥 |
| `--host` | `-h` | 目标主机 | - |
| `--user` | `-u` | 远程用户名 | 当前用户 |
| `--port` | `-p` | SSH端口 | 22 |
| `--sudo` | | 使用sudo权限 | `false` |
| `--replace` | `-r` | 替换已存在的密钥 | `false` |
| `--test` | | 测试连接但不修改 | `false` |

#### 示例

```bash
# 使用默认密钥部署
sshkm deploy user@server.com

# 指定密钥部署
sshkm deploy --key my-key --host user@server.com

# 指定端口
sshkm deploy my-key user@server.com --port 2222

# 测试部署（不实际修改）
sshkm deploy my-key user@server.com --test

# 替换已存在的密钥
sshkm deploy my-key user@server.com --replace
```

#### 输出示例

```
🚀 正在部署公钥到服务器...

📋 部署信息
   密钥: my-key (ed25519)
   主机: user@server.com
   端口: 22

🔍 连接测试...
   ✅ 可以连接到服务器

📤 上传公钥...
   ✅ 公钥已添加到 ~/.ssh/authorized_keys
   ✅ 权限已设置为 0600

🧪 验证部署...
   ✅ 可以使用新密钥连接

✅ 部署成功！

💡 提示: 使用 `sshkm connect my-key user@server.com` 测试连接
```

---

### 5. connect - 连接服务器

使用指定的密钥连接到远程服务器。

#### 语法

```bash
sshkm connect [密钥名称] <主机> [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--key` | `-k` | 指定密钥名称 | 默认密钥 |
| `--host` | `-h` | 目标主机 | - |
| `--user` | `-u` | 远程用户名 | 当前用户 |
| `--port` | `-p` | SSH端口 | 22 |
| `--command` | `-c` | 执行命令后退出 | - |
| `--tunnel` | `-t` | 创建SSH隧道 | - |

#### 示例

```bash
# 使用默认密钥连接
sshkm connect user@server.com

# 指定密钥连接
sshkm connect --key my-key --host user@server.com

# 执行远程命令
sshkm connect my-key user@server.com --command "ls -la"

# 创建端口转发隧道
sshkm connect my-key user@server.com --tunnel "8080:localhost:80"
```

---

### 6. rotate - 轮换密钥

安全地轮换旧密钥为新密钥。

#### 语法

```bash
sshkm rotate <旧密钥名称> [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--new-name` | `-n` | 新密钥名称 | `<旧名>_new` |
| `--type` | `-t` | 新密钥类型 | 与旧密钥相同 |
| `--keep-old` | `-k` | 保留旧密钥 | `false` |
| `--auto-deploy` | `-a` | 自动部署到已知服务器 | `false` |
| `--force` | `-f` | 强制轮换（跳过确认） | `false` |

#### 示例

```bash
# 轮换密钥（交互式确认）
sshkm rotate old-key

# 轮换并自动部署到已知服务器
sshkm rotate old-key --auto-deploy

# 轮换并保留旧密钥
sshkm rotate old-key --keep-old

# 强制轮换（不询问确认）
sshkm rotate old-key --force
```

#### 输出示例

```
🔄 开始密钥轮换流程...

📋 轮换计划
   旧密钥: old-key (rsa, 2048 bits)
   新密钥: old-key_new (ed25519, 256 bits)
   操作: 删除旧密钥，创建新密钥

⚠️  警告: 此操作将：
   1. 备份旧密钥
   2. 生成新密钥
   3. （可选）部署到服务器
   4. （可选）删除旧密钥

❓ 确认继续？[y/N] y

✅ 轮换成功！
   📁 旧密钥已备份: ~/.ssh/backups/old-key.20240115.bak
   🔑 新密钥已生成: old-key_new

💡 提示: 使用 `sshkm deploy old-key_new <server>` 部署新密钥
```

---

### 7. backup - 备份密钥

备份密钥到安全位置。

#### 语法

```bash
sshkm backup [密钥名称] [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--all` | `-a` | 备份所有密钥 | `false` |
| `--output` | `-o` | 输出目录 | `~/.ssh/backups/` |
| `--encrypt` | `-e` | 加密备份 | `false` |
| `--compress` | `-c` | 压缩备份 | `true` |

#### 示例

```bash
# 备份单个密钥
sshkm backup my-key

# 备份所有密钥
sshkm backup --all

# 加密备份
sshkm backup my-key --encrypt

# 备份到指定目录
sshkm backup --all --output /path/to/backups
```

---

### 8. restore - 恢复密钥

从备份恢复密钥。

#### 语法

```bash
sshkm restore <备份文件> [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--key` | `-k` | 只恢复指定密钥 | - |
| `--overwrite` | `-o` | 覆盖已存在的密钥 | `false` |
| `--list` | `-l` | 列出备份内容 | `false` |

#### 示例

```bash
# 列出备份内容
sshkm restore backup.tar.gz --list

# 恢复所有密钥
sshkm restore backup.tar.gz

# 恢复指定密钥
sshkm restore backup.tar.gz --key my-key
```

---

### 9. delete - 删除密钥

删除指定的密钥。

#### 语法

```bash
sshkm delete <密钥名称> [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--force` | `-f` | 强制删除（跳过确认） | `false` |
| `--backup` | `-b` | 删除前备份 | `true` |
| `--shred` | `-s` | 安全删除（覆写文件） | `false` |

#### 示例

```bash
# 删除密钥（交互式确认）
sshkm delete old-key

# 强制删除
sshkm delete old-key --force

# 安全删除（覆写）
sshkm delete old-key --shred
```

---

## 配置命令

### 10. config - 配置管理

管理工具配置。

#### 语法

```bash
sshkm config [子命令] [选项]
```

#### 子命令

| 子命令 | 描述 |
|--------|------|
| `show` | 显示当前配置 |
| `set` | 设置配置项 |
| `get` | 获取配置项 |
| `edit` | 编辑配置文件 |
| `reset` | 重置为默认配置 |

#### 示例

```bash
# 显示配置
sshkm config show

# 设置默认密钥类型
sshkm config set default_type ed25519

# 获取配置项
sshkm config get default_type

# 编辑配置文件
sshkm config edit

# 重置配置
sshkm config reset
```

---

## 高级命令

### 11. doctor - 系统诊断

检查SSH环境并诊断问题。

#### 语法

```bash
sshkm doctor [选项]
```

#### 选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--fix` | `-f` | 尝试自动修复问题 | `false` |
| `--full` | | 完整诊断 | `false` |

#### 示例

```bash
# 基本诊断
sshkm doctor

# 诊断并尝试修复
sshkm doctor --fix

# 完整诊断
sshkm doctor --full
```

#### 输出示例

```
🩺 SSH密钥管理工具诊断...

📋 系统信息
   OS: Linux 5.15.0-91-generic
   Shell: bash 5.1.16
   OpenSSH: OpenSSH_8.9p1

🔍 检查项
   [✅] SSH目录权限 (~/.ssh)
   [✅] 私钥权限
   [✅] 公钥权限
   [✅] ssh-agent 运行状态
   [⚠️] 密钥密码强度（部分密钥无密码）
   [✅] 配置文件格式

💡 建议
   1. 为无密码的密钥设置密码短语
   2. 考虑定期备份密钥

✅ 诊断完成！发现 1 个警告，0 个错误。
```

---

## 全局选项

| 选项 | 简写 | 描述 |
|------|------|------|
| `--help` | `-h` | 显示帮助信息 |
| `--version` | `-v` | 显示版本信息 |
| `--verbose` | `-V` | 详细输出 |
| `--quiet` | `-q` | 静默模式 |
| `--config` | `-c` | 指定配置文件 |
| `--no-color` | | 禁用彩色输出 |

---

## 环境变量

| 变量名 | 描述 |
|--------|------|
| `SSHKM_CONFIG` | 配置文件路径 |
| `SSHKM_SSH_DIR` | SSH目录路径 |
| `SSHKM_BACKUP_DIR` | 备份目录路径 |
| `SSHKM_NO_COLOR` | 禁用彩色输出 |

---

## 退出码

| 退出码 | 含义 |
|--------|------|
| 0 | 成功 |
| 1 | 通用错误 |
| 2 | 命令行参数错误 |
| 3 | 配置错误 |
| 4 | 密钥错误 |
| 5 | 权限错误 |
| 6 | 网络/连接错误 |
| 7 | 用户中断 |

---

## 下一步

- 查看 [使用示例](./examples.md) 学习实际应用场景
- 阅读 [故障排查指南](./troubleshooting.md) 解决常见问题
