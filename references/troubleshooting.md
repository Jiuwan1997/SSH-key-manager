# SSH密钥管理工具 - 故障排查指南

## 目录

- [快速诊断](#快速诊断)
- [常见问题](#常见问题)
- [权限问题](#权限问题)
- [连接问题](#连接问题)
- [密钥问题](#密钥问题)
- [高级调试](#高级调试)
- [获取帮助](#获取帮助)

---

## 快速诊断

### 第一步：运行 doctor 命令

遇到问题时，首先运行诊断命令：

```bash
sshkm doctor --fix
```

这会自动检查并修复大部分常见问题。

### 第二步：查看详细日志

如果问题仍然存在，使用详细模式重新运行命令：

```bash
sshkm --verbose [你的命令]
```

### 第三步：检查基础SSH

验证基础SSH是否正常工作：

```bash
# 测试SSH连接（不使用sshkm）
ssh -v user@server.com

# 检查SSH版本
ssh -V

# 检查本地SSH配置
ls -la ~/.ssh/
```

---

## 常见问题

### 问题1："Permission denied (publickey)"

**症状**：尝试连接时提示权限拒绝。

**可能原因**：

| 原因 | 检查方法 | 解决方案 |
|------|----------|----------|
| 公钥未部署到服务器 | `ssh user@server "cat ~/.ssh/authorized_keys"` | 重新部署公钥 |
| 私钥权限太开放 | `ls -l ~/.ssh/your-key` | 修复权限 |
| 私钥不是指定的那个 | 检查 ~/.ssh/config | 确认 IdentityFile |
| 服务器端 authorized_keys 权限错误 | 检查服务器权限 | 服务器端修复 |

**分步排查**：

```bash
# 1. 检查本地私钥权限
ls -l ~/.ssh/my-key
# 应该是：-rw------- (0600)

# 2. 如果权限不对，修复它
chmod 600 ~/.ssh/my-key
chmod 644 ~/.ssh/my-key.pub

# 3. 检查公钥是否在服务器上
ssh user@server.com "ls -la ~/.ssh/"

# 4. 尝试手动添加公钥
cat ~/.ssh/my-key.pub | ssh user@server.com "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

# 5. 使用 -v 选项查看详细连接过程
ssh -v -i ~/.ssh/my-key user@server.com
```

---

### 问题2："Bad permissions on ~/.ssh/config"

**症状**：提示配置文件权限错误。

**修复方法**：

```bash
# 修复 .ssh 目录权限
chmod 700 ~/.ssh

# 修复配置文件权限
chmod 600 ~/.ssh/config

# 修复所有私钥权限
chmod 600 ~/.ssh/id_*
chmod 600 ~/.ssh/*[!.pub]  # 所有非 .pub 文件

# 修复公钥权限
chmod 644 ~/.ssh/*.pub

# 再次检查
sshkm doctor
```

---

### 问题3：密钥密码短语忘记了

**症状**：无法解锁加密的私钥。

**解决方案**：

⚠️ **注意：没有办法恢复丢失的密码短语！**

```bash
# 1. 确认密钥真的无法解锁
ssh-keygen -y -f ~/.ssh/my-key
# 会提示输入密码，如果忘记了只能...

# 2. 生成新密钥
sshkm generate --name my-key-new

# 3. 部署新密钥到所有服务器
sshkm deploy my-key-new user@server1.com
sshkm deploy my-key-new user@server2.com
# ...

# 4. 确认新密钥可以工作后，删除旧密钥
sshkm delete my-key

# 5. （可选）重命名新密钥
mv ~/.ssh/my-key-new ~/.ssh/my-key
mv ~/.ssh/my-key-new.pub ~/.ssh/my-key.pub
```

**预防措施**：
- 使用密码管理器保存密码短语
- 考虑使用 ssh-agent 缓存密码
- 定期备份密钥（包括密码！）

---

### 问题4："Host key verification failed"

**症状**：连接到已知主机时提示密钥验证失败。

**原因**：服务器的SSH密钥可能已经改变（重装系统等）。

**解决方案**：

```bash
# 1. 查看错误信息，确认是哪个主机
# 错误示例：
# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
# @    WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!     @
# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@

# 2. 移除旧的主机密钥
ssh-keygen -R server.com
# 或者
ssh-keygen -R 192.168.1.100

# 3. 或者直接编辑 ~/.ssh/known_hosts
# 找到对应行并删除

# 4. 重新连接（会提示接受新密钥）
ssh user@server.com
```

---

## 权限问题

### 问题5：无法写入 ~/.ssh 目录

**症状**：生成密钥时提示权限被拒绝。

**检查清单**：

```bash
# 1. 检查 .ssh 目录是否存在
ls -ld ~/.ssh

# 2. 如果不存在，创建它
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# 3. 检查所有者
ls -ld ~/.ssh
# 应该是你的用户，不是 root

# 4. 如果所有者不对，修复它
sudo chown -R $USER:$USER ~/.ssh

# 5. 检查磁盘空间
df -h ~/

# 6. 检查是否有文件锁
ls -la ~/.ssh/ | grep lock
```

---

### 问题6：sudo 后无法使用密钥

**症状**：普通用户可以连接，但 sudo 后不行。

**原因**：sudo 后使用的是 root 的 SSH 配置。

**解决方案**：

```bash
# 方案1：使用 -E 保留环境
sudo -E ssh user@server.com

# 方案2：指定密钥文件
sudo ssh -i /home/youruser/.ssh/your-key user@server.com

# 方案3：为 root 也部署密钥
sudo cp ~/.ssh/your-key /root/.ssh/
sudo cp ~/.ssh/your-key.pub /root/.ssh/
sudo chmod 600 /root/.ssh/your-key
```

---

## 连接问题

### 问题7：连接超时

**症状**：连接时卡住，最后超时。

**排查步骤**：

```bash
# 1. 测试网络连通性
ping server.com

# 2. 测试SSH端口
telnet server.com 22
# 或
nc -zv server.com 22

# 3. 检查防火墙
# 本地防火墙
sudo iptables -L -n
sudo ufw status

# 4. 尝试详细输出
ssh -vvv user@server.com

# 5. 尝试其他端口（如果服务器配置了）
ssh -p 2222 user@server.com

# 6. 检查 DNS
nslookup server.com
dig server.com

# 7. 尝试用 IP 地址
ssh user@192.168.1.100
```

---

### 问题8：连接被重置（Connection reset by peer）

**症状**：连接刚建立就断开。

**可能原因**：

```bash
# 1. 服务器端 SSHD 配置问题
# 检查服务器日志
ssh user@server.com "sudo tail -f /var/log/auth.log"

# 2. 尝试用不同的加密算法
ssh -c aes256-ctr user@server.com

# 3. 检查 MTU 问题
ping -M do -s 1472 server.com

# 4. 禁用 TCP 时间戳（有时在 NAT 后有问题）
sudo sysctl -w net.ipv4.tcp_timestamps=0
```

---

## 密钥问题

### 问题9：密钥格式不正确

**症状**：提示 "invalid format"。

**检查和修复**：

```bash
# 1. 检查私钥内容
cat ~/.ssh/my-key

# 应该类似：
# -----BEGIN OPENSSH PRIVATE KEY-----
# ...
# -----END OPENSSH PRIVATE KEY-----

# 2. 检查是否有 Windows 换行符
cat -A ~/.ssh/my-key
# 不应该看到 ^M 字符

# 3. 如果有，修复换行符
sed -i 's/\r$//' ~/.ssh/my-key

# 4. 验证密钥
ssh-keygen -l -f ~/.ssh/my-key

# 5. 如果损坏，从备份恢复
sshkm restore ~/.ssh/backups/my-key.bak.tar.gz

# 6. 或者重新生成
```

---

### 问题10：密钥可以工作，但 sshkm 找不到

**症状**：直接用 `ssh -i` 可以，但 `sshkm` 报错。

**解决方案**：

```bash
# 1. 检查 sshkm 知道的密钥
sshkm list --all

# 2. 如果密钥不在列表中，导入它
sshkm import ~/.ssh/my-existing-key

# 3. 或者检查配置
sshkm config show

# 4. 确认 SSH 目录配置正确
echo $SSHKM_SSH_DIR
ls -la ~/.ssh/

# 5. 重置配置（如果需要）
sshkm config reset
```

---

## 高级调试

### 启用详细日志

```bash
# 方法1：命令行选项
sshkm --verbose [命令]

# 方法2：环境变量
export SSHKM_VERBOSE=1
sshkm [命令]

# 方法3：配置文件
sshkm config set log_level debug
```

### SSH 原生调试

```bash
# 最详细的 SSH 调试
ssh -vvv -i ~/.ssh/my-key user@server.com

# 保存调试日志
ssh -vvv user@server.com 2> ssh-debug.log

# 分析日志
grep -i "offering" ssh-debug.log  # 查看提供的认证方式
grep -i "failure" ssh-debug.log   # 查看失败信息
```

### 服务器端日志查看

```bash
# 连接到服务器并查看实时日志
ssh user@server.com "sudo tail -f /var/log/auth.log" &

# 然后尝试连接，观察服务器端输出

# CentOS/RHEL
sudo tail -f /var/log/secure

# 查看 SSHD 配置
ssh user@server.com "sudo sshd -T"
```

---

## 重置和恢复

### 完全重置 sshkm

```bash
# 1. 备份现有密钥（重要！）
sshkm backup --all --output ~/ssh-backup-$(date +%Y%m%d)

# 2. 重置配置
sshkm config reset

# 3. （可选）删除 sshkm 的数据目录
rm -rf ~/.config/sshkm/

# 4. 重新安装（如果需要）
# 重新运行安装脚本

# 5. 恢复密钥
sshkm restore ~/ssh-backup-20240115/backup.tar.gz
```

---

## 获取帮助

### 收集诊断信息

在寻求帮助前，收集以下信息：

```bash
# 1. 运行诊断
sshkm doctor --full > doctor-report.txt

# 2. 收集系统信息
{
    echo "=== System Info ==="
    uname -a
    echo ""
    echo "=== SSH Version ==="
    ssh -V
    echo ""
    echo "=== sshkm Version ==="
    sshkm --version
    echo ""
    echo "=== SSH Directory ==="
    ls -la ~/.ssh/
    echo ""
    echo "=== sshkm Config ==="
    sshkm config show
} > debug-info.txt

# 3. 复现问题并记录日志
sshkm --verbose [你的命令] 2>&1 | tee command.log
```

### 在哪里寻求帮助

1. **先看文档**
   - 快速上手指南：[quickstart.md](./quickstart.md)
   - 命令参考：[commands.md](./commands.md)
   - 使用示例：[examples.md](./examples.md)

2. **GitHub Issues**
   - 访问项目仓库提交 Issue
   - 附上收集到的诊断信息

3. **社区论坛**
   - Stack Overflow（标签：ssh, ssh-keys）
   - Reddit r/ssh

---

## 预防问题的最佳实践

1. **定期备份密钥**
   ```bash
   sshkm backup --all --encrypt --output /secure/backup/location
   ```

2. **运行定期检查**
   ```bash
   # 每周一次
   sshkm doctor
   ```

3. **使用版本控制管理配置**
   ```bash
   # 将 ~/.ssh/config 加入 Git（不要加入私钥！）
   ```

4. **设置监控和告警**
   - 监控 SSH 日志中的失败尝试
   - 设置密钥过期提醒

---

## 问题解决检查清单

遇到问题时，按顺序检查：

- [ ] 运行 `sshkm doctor --fix`
- [ ] 检查文件权限（0600 for keys, 0700 for ~/.ssh）
- [ ] 确认公钥已部署到服务器
- [ ] 用 `-v` 选项查看详细日志
- [ ] 测试原生 SSH 连接
- [ ] 检查网络和防火墙
- [ ] 查看服务器端日志
- [ ] 从备份恢复（如果需要）

---

## 下一步

- 仍然有问题？查看 [命令参考](./commands.md)
- 想学习更多？查看 [使用示例](./examples.md)
- 新用户？从 [快速上手指南](./quickstart.md) 开始
