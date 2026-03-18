# SSH 最佳实践指南

## 1. 密钥选择

### 推荐使用 Ed25519
- 更安全（基于椭圆曲线密码学）
- 更快速
- 密钥更短
- 现代系统广泛支持

### RSA 密钥建议
- 至少 4096 位
- 避免使用 2048 位以下的密钥
- 计划逐步迁移到 Ed25519

## 2. 密钥管理

### 生成密钥
```bash
# Ed25519 (推荐)
ssh-keygen -t ed25519 -C "user@host"

# RSA (4096位)
ssh-keygen -t rsa -b 4096 -C "user@host"
```

### 密钥密码
- 始终为私钥设置强密码
- 使用 ssh-agent 缓存密码
- 考虑使用硬件安全密钥（YubiKey等）

## 3. 密钥权限

### 正确的权限设置
```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_*
chmod 644 ~/.ssh/id_*.pub
chmod 600 ~/.ssh/authorized_keys
```

## 4. 服务器配置

### sshd_config 建议
```
# 禁用密码认证
PasswordAuthentication no

# 禁用 root 登录
PermitRootLogin no

# 只允许特定用户
AllowUsers user1 user2

# 使用非标准端口
Port 2222

# 禁用空密码
PermitEmptyPasswords no

# 启用密钥认证
PubkeyAuthentication yes

# 限制认证尝试
MaxAuthTries 3

# 空闲超时
ClientAliveInterval 300
ClientAliveCountMax 2
```

## 5. 密钥轮换

### 轮换策略
- 每 90 天轮换一次密钥
- 敏感系统每 30 天轮换
- 先部署新密钥，再删除旧密钥
- 保留旧密钥至少 1-2 周作为备份

## 6. 备份策略

### 密钥备份
- 加密备份
- 离线存储
- 地理分散备份
- 定期测试恢复流程

## 7. 监控与审计

### 监控内容
- SSH 登录日志
- 认证失败尝试
- 异常时间的登录
- 异常来源的登录

### 常用命令
```bash
# 查看 SSH 日志
tail -f /var/log/auth.log  # Debian/Ubuntu
tail -f /var/log/secure    # CentOS/RHEL

# 查看当前登录
w
who

# 查看登录历史
last
```

## 8. 安全加固

### 附加措施
- 使用 fail2ban 防止暴力破解
- 配置防火墙限制 SSH 访问源
- 使用双因素认证（2FA）
- 考虑使用 SSH 证书而非普通密钥
- 定期更新 SSH 软件版本
