# SSH密钥管理工具 - 使用示例和常见场景

## 目录

- [日常使用场景](#日常使用场景)
- [团队协作场景](#团队协作场景)
- [安全最佳实践](#安全最佳实践)
- [自动化工作流](#自动化工作流)
- [高级技巧](#高级技巧)

---

## 日常使用场景

### 场景1：个人开发者 - 管理多台服务器

**问题描述**：你是一名开发者，有5台不同的服务器需要管理，不想为每台服务器都输入密码。

**解决方案**：

```bash
# 1. 生成一个主密钥
sshkm generate --name dev-main --type ed25519 --comment "dev@personal"

# 2. 部署到所有服务器
sshkm deploy dev-main user@server1.com
sshkm deploy dev-main user@server2.com
sshkm deploy dev-main user@server3.com
sshkm deploy dev-main user@server4.com
sshkm deploy dev-main user@server5.com

# 3. 为了方便，创建快捷连接
# 编辑 ~/.ssh/config
sshkm config edit
```

**~/.ssh/config 示例配置**：

```ssh-config
Host server1
    HostName server1.com
    User user
    IdentityFile ~/.ssh/dev-main

Host server2
    HostName server2.com
    User user
    IdentityFile ~/.ssh/dev-main

# 以此类推...
```

**使用快捷方式连接**：

```bash
ssh server1  # 不再需要输入密钥名称！
```

---

### 场景2：临时访问 - 给朋友一次性访问权限

**问题描述**：朋友需要临时访问你的服务器，只需要24小时，之后要撤销访问。

**解决方案**：

```bash
# 1. 生成一个临时密钥
sshkm generate --name temp-friend --type ed25519 --no-passphrase

# 2. 显示公钥，让朋友添加到他们的服务器
sshkm show temp-friend --public

# 或者直接部署到朋友的服务器
sshkm deploy temp-friend friend@their-server.com

# 3. 24小时后，删除临时密钥
sshkm delete temp-friend --shred
```

---

### 场景3：密钥分类 - 工作和个人分离

**问题描述**：你不想用同一个密钥访问工作服务器和个人服务器，希望完全隔离。

**解决方案**：

```bash
# 1. 生成工作密钥
sshkm generate --name work-key --type ed25519 --comment "name@company.com"

# 2. 生成个人密钥
sshkm generate --name personal-key --type ed25519 --comment "name@personal.com"

# 3. 查看所有密钥
sshkm list --long

# 输出：
# ┌──────────────┬─────────┬─────────────────┬─────────┐
# │ 名称         │ 类型    │ 指纹            │ 状态    │
# ├──────────────┼─────────┼─────────────────┼─────────┤
# │ work-key     │ ed25519 │ SHA256:abc...   │ ✅ 活跃 │
# │ personal-key │ ed25519 │ SHA256:def...   │ ✅ 活跃 │
# └──────────────┴─────────┴─────────────────┴─────────┘

# 4. 部署到对应的服务器
sshkm deploy work-key user@work-server.com
sshkm deploy personal-key user@personal-server.com
```

---

## 团队协作场景

### 场景4：团队新项目 - 统一部署密钥

**问题描述**：团队启动了一个新项目，有10台服务器，5个团队成员都需要访问。

**解决方案**：

```bash
# 方案A：每个人使用自己的密钥（推荐）

# 1. 每个团队成员生成自己的密钥
# 成员1：
sshkm generate --name team-alice --comment "alice@company.com"

# 成员2：
sshkm generate --name team-bob --comment "bob@company.com"

# 2. 收集所有公钥
# 团队成员将公钥发送给管理员

# 3. 管理员批量部署所有公钥到服务器
# 管理员脚本示例：
for key in alice.pub bob.pub charlie.pub; do
    ssh-copy-id -i $key user@server1.com
    ssh-copy-id -i $key user@server2.com
    # ...
done

# 或者使用 sshkm 的批量部署功能（如果支持）
```

**方案B：使用共享部署密钥（适用于自动化）**

```bash
# 1. 生成部署密钥
sshkm generate --name deploy-key --type ed25519 --comment "deploy@company.com"

# 2. 将私钥安全地分发给需要的团队成员
# （注意：这只适用于完全信任的团队）

# 3. 部署到所有服务器
sshkm deploy deploy-key user@server1.com
sshkm deploy deploy-key user@server2.com
# ...
```

---

### 场景5：员工离职 - 快速撤销访问

**问题描述**：团队成员离职了，需要快速从所有服务器撤销他们的访问权限。

**解决方案**：

```bash
# 1. 首先，确认要撤销的密钥指纹
sshkm list --long  # 找到离职员工的密钥指纹

# 2. 编写脚本从所有服务器移除该密钥
#!/bin/bash
KEY_FINGERPRINT="SHA256:xxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
SERVERS=("server1.com" "server2.com" "server3.com")

for server in "${SERVERS[@]}"; do
    echo "处理服务器: $server"
    ssh user@$server "
        # 备份 authorized_keys
        cp ~/.ssh/authorized_keys ~/.ssh/authorized_keys.bak
        
        # 移除匹配的密钥
        grep -v \"$KEY_FINGERPRINT\" ~/.ssh/authorized_keys > ~/.ssh/authorized_keys.tmp
        mv ~/.ssh/authorized_keys.tmp ~/.ssh/authorized_keys
        
        # 设置正确权限
        chmod 600 ~/.ssh/authorized_keys
    "
done

echo "✅ 访问权限已撤销"
```

**预防措施**：

```bash
# 定期轮换密钥
sshkm rotate old-team-key --auto-deploy

# 为每个项目使用独立的密钥
sshkm generate --name project-x-key
sshkm generate --name project-y-key
```

---

## 安全最佳实践

### 场景6：生产环境 - 高安全性配置

**问题描述**：需要管理生产服务器，要求最高的安全性标准。

**解决方案**：

```bash
# 1. 生成强密钥，带密码短语
sshkm generate \
    --name prod-main \
    --type ed25519 \
    --comment "admin@prod" \
    --passphrase "your-strong-passphrase-here"  # 或者交互式输入

# 2. 备份密钥（加密）
sshkm backup prod-main --encrypt --output /secure/location/

# 3. 限制密钥使用（服务器端配置）
# 在服务器上编辑 ~/.ssh/authorized_keys，添加限制：
# from="192.168.1.0/24",command="your-command" ssh-ed25519 ...

# 4. 设置定期轮换提醒
# 使用 cron 每个月提醒一次
# 0 0 1 * * sshkm doctor && echo "考虑轮换密钥"

# 5. 每3个月轮换一次密钥
sshkm rotate prod-main --keep-old --auto-deploy
```

---

### 场景7：密钥审计 - 定期检查

**问题描述**：需要定期审计谁在访问服务器，使用了什么密钥。

**解决方案**：

```bash
#!/bin/bash
# audit-keys.sh - 密钥审计脚本

echo "🔍 开始密钥审计..."
date

echo ""
echo "📋 本地密钥列表："
sshkm list --long

echo ""
echo "🔐 服务器密钥检查："
SERVERS=("server1.com" "server2.com")

for server in "${SERVERS[@]}"; do
    echo ""
    echo "--- $server ---"
    ssh user@$server "
        echo '✅ 授权密钥数量:' \$(wc -l < ~/.ssh/authorized_keys)
        echo '🔑 密钥列表：'
        cat ~/.ssh/authorized_keys | while read key; do
            echo \$key | awk '{print \$NF}'
        done
    "
done

echo ""
echo "⏰ 最后登录时间："
last -5

echo ""
echo "✅ 审计完成"
```

**使用方法**：

```bash
# 每月运行一次审计
./audit-keys.sh > audit-$(date +%Y%m%d).log
```

---

## 自动化工作流

### 场景8：CI/CD - 自动化部署密钥

**问题描述**：使用 GitHub Actions / GitLab CI 自动部署代码到服务器。

**解决方案**：

```bash
# 1. 生成专门的部署密钥
sshkm generate \
    --name ci-deploy-key \
    --type ed25519 \
    --comment "ci@deploy" \
    --no-passphrase

# 2. 部署到服务器
sshkm deploy ci-deploy-key deploy@your-server.com

# 3. 在 CI/CD 平台配置密钥
# GitHub Actions:
#   - Settings → Secrets and variables → Actions
#   - 添加 SSH_PRIVATE_KEY 秘密变量，内容是私钥

# 4. GitHub Actions 工作流示例 (.github/workflows/deploy.yml)
cat > .github/workflows/deploy.yml << 'EOF'
name: Deploy to Server

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup SSH
        env:
          SSH_PRIVATE_KEY: ${{ secrets.SSH_PRIVATE_KEY }}
        run: |
          mkdir -p ~/.ssh
          echo "$SSH_PRIVATE_KEY" > ~/.ssh/deploy_key
          chmod 600 ~/.ssh/deploy_key
          ssh-keyscan your-server.com >> ~/.ssh/known_hosts
      
      - name: Deploy
        run: |
          ssh -i ~/.ssh/deploy_key deploy@your-server.com "
            cd /path/to/project
            git pull origin main
            # 其他部署命令...
          "
EOF
```

---

### 场景9：批量管理 - 使用 Ansible

**问题描述**：有50台服务器需要统一管理密钥。

**解决方案**：

```yaml
# Ansible playbook: manage-ssh-keys.yml
---
- name: 管理SSH密钥
  hosts: all
  become: yes
  vars:
    ssh_keys:
      - name: alice
        key: "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAA... alice@company.com"
        state: present
      - name: bob
        key: "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAA... bob@company.com"
        state: present
      - name: old-key
        key: "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQ..."
        state: absent

  tasks:
    - name: 确保 .ssh 目录存在
      file:
        path: "~{{ ansible_user }}/.ssh"
        state: directory
        mode: '0700'
        owner: "{{ ansible_user }}"

    - name: 管理授权密钥
      ansible.posix.authorized_key:
        user: "{{ ansible_user }}"
        key: "{{ item.key }}"
        state: "{{ item.state }}"
      loop: "{{ ssh_keys }}"
```

**使用方法**：

```bash
# 1. 生成 Ansible 清单文件 (inventory.ini)
cat > inventory.ini << 'EOF'
[servers]
server1.com ansible_user=admin
server2.com ansible_user=admin
server3.com ansible_user=admin
EOF

# 2. 运行 playbook
ansible-playbook -i inventory.ini manage-ssh-keys.yml
```

---

## 高级技巧

### 场景10：SSH证书 - 使用证书代替密钥

**问题描述**：想要更高级的认证方式，支持过期时间和权限控制。

**解决方案**：

```bash
# 1. 生成 CA（证书颁发机构）密钥
sshkm generate --name ssh-ca --type ed25519 --comment "SSH CA"

# 2. 生成用户密钥
sshkm generate --name user-alice --type ed25519 --comment "alice"

# 3. 使用 CA 签名用户密钥（有效期30天）
ssh-keygen \
    -s ~/.ssh/ssh-ca \
    -I "alice-user" \
    -n alice \
    -V +30d \
    ~/.ssh/user-alice.pub

# 这会生成 user-alice-cert.pub

# 4. 在服务器上配置信任 CA
# 在服务器的 /etc/ssh/sshd_config 中添加：
# TrustedUserCAKeys /etc/ssh/ca.pub

# 5. 将 CA 公钥复制到服务器
scp ~/.ssh/ssh-ca.pub user@server:/etc/ssh/ca.pub

# 6. 现在用户可以使用证书登录了
ssh -i ~/.ssh/user-alice user@server.com
```

---

### 场景11：多重因素认证 - SSH + 2FA

**问题描述**：想要在SSH密钥基础上增加第二因素认证。

**解决方案**：

```bash
# 服务器端配置：

# 1. 安装 Google Authenticator
sudo apt install libpam-google-authenticator  # Debian/Ubuntu
# 或
sudo yum install google-authenticator  # CentOS/RHEL

# 2. 为每个用户设置 2FA
google-authenticator

# 3. 配置 PAM
# 编辑 /etc/pam.d/sshd，添加：
# auth required pam_google_authenticator.so

# 4. 配置 SSHD
# 编辑 /etc/ssh/sshd_config，设置：
# ChallengeResponseAuthentication yes
# AuthenticationMethods publickey,keyboard-interactive

# 5. 重启 SSHD
sudo systemctl restart sshd

# 客户端连接：
# ssh user@server.com  # 先使用密钥，然后输入验证码
```

---

### 场景12：密钥代理跳转 - 通过跳板机访问内网

**问题描述**：需要通过跳板机（Bastion Host）访问内网服务器。

**解决方案**：

```bash
# 1. 编辑 SSH 配置
cat >> ~/.ssh/config << 'EOF'
# 跳板机
Host bastion
    HostName bastion.example.com
    User admin
    IdentityFile ~/.ssh/bastion-key

# 内网服务器（通过跳板机）
Host internal-server
    HostName 192.168.1.100
    User admin
    IdentityFile ~/.ssh/internal-key
    ProxyJump bastion
EOF

# 2. 直接连接内网服务器
ssh internal-server

# 或者使用 ProxyCommand 方式（旧版本）
# ProxyCommand ssh -W %h:%p bastion

# 也可以使用 sshkm 连接
sshkm connect internal-key internal-server
```

---

## 总结速查表

| 任务 | 命令 |
|------|------|
| 生成密钥 | `sshkm generate --name my-key` |
| 部署密钥 | `sshkm deploy my-key user@server` |
| 列出密钥 | `sshkm list` |
| 查看详情 | `sshkm show my-key` |
| 轮换密钥 | `sshkm rotate old-key` |
| 备份密钥 | `sshkm backup --all` |
| 删除密钥 | `sshkm delete old-key` |
| 诊断问题 | `sshkm doctor --fix` |

---

## 下一步

- 遇到问题？查看 [故障排查指南](./troubleshooting.md)
- 需要命令参考？查看 [完整命令参考](./commands.md)
- 新手入门？查看 [快速上手指南](./quickstart.md)
