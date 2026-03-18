# Paramiko 使用指南

## 概述
Paramiko 是一个用于 Python 的 SSHv2 协议实现库，提供了客户端和服务器功能。

## 安装

```bash
pip install paramiko
```

## 基本使用

### 1. 连接到 SSH 服务器

```python
import paramiko

# 创建 SSH 客户端
ssh = paramiko.SSHClient()

# 自动添加未知主机密钥（生产环境请谨慎使用）
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

# 连接（密码认证）
ssh.connect(
    hostname='example.com',
    port=22,
    username='user',
    password='password'
)

# 连接（密钥认证）
ssh.connect(
    hostname='example.com',
    port=22,
    username='user',
    key_filename='/path/to/private/key'
)

# 执行命令
stdin, stdout, stderr = ssh.exec_command('ls -l')

# 获取输出
print(stdout.read().decode())

# 关闭连接
ssh.close()
```

### 2. SFTP 文件传输

```python
import paramiko

# 建立 SSH 连接
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('example.com', username='user', password='password')

# 创建 SFTP 客户端
sftp = ssh.open_sftp()

# 上传文件
sftp.put('/local/path/file.txt', '/remote/path/file.txt')

# 下载文件
sftp.get('/remote/path/file.txt', '/local/path/file.txt')

# 列出目录
files = sftp.listdir('/remote/path')

# 关闭 SFTP 和 SSH
sftp.close()
ssh.close()
```

### 3. 使用 SSH 密钥

```python
import paramiko
from paramiko.ssh_exception import SSHException

# 加载私钥
private_key = paramiko.RSAKey.from_private_key_file('/path/to/private/key')

# 或者使用 Ed25519 密钥
private_key = paramiko.Ed25519Key.from_private_key_file('/path/to/private/key')

# 连接
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    ssh.connect(
        hostname='example.com',
        username='user',
        pkey=private_key
    )
    print("连接成功")
except SSHException as e:
    print(f"连接失败: {e}")
finally:
    ssh.close()
```

### 4. 主机密钥验证

```python
import paramiko

# 方式1: 自动添加（不安全）
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

# 方式2: 拒绝未知主机（安全）
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.RejectPolicy)

# 方式3: 警告但继续
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.WarningPolicy)

# 方式4: 加载已知主机
ssh = paramiko.SSHClient()
ssh.load_system_host_keys()  # 加载系统已知主机
ssh.load_host_keys('/path/to/known_hosts')  # 加载自定义文件
```

### 5. 处理错误和超时

```python
import paramiko
import socket

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    ssh.connect(
        hostname='example.com',
        username='user',
        password='password',
        timeout=10,  # 连接超时（秒）
        banner_timeout=10,  # Banner超时
        auth_timeout=10  # 认证超时
    )
except socket.timeout:
    print("连接超时")
except paramiko.AuthenticationException:
    print("认证失败")
except paramiko.SSHException as e:
    print(f"SSH错误: {e}")
finally:
    ssh.close()
```

## 高级用法

### 1. 交互式 Shell

```python
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('example.com', username='user', password='password')

# 创建交互式 Shell
channel = ssh.invoke_shell()

# 发送命令
channel.send('ls -l\n')

# 接收输出
import time
time.sleep(1)  # 等待输出
output = channel.recv(4096).decode()
print(output)

channel.close()
ssh.close()
```

### 2. 端口转发

```python
import paramiko

# 本地端口转发
# 将本地端口 8080 转发到远程主机的 80 端口
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('example.com', username='user', password='password')

transport = ssh.get_transport()
local_port = 8080
remote_host = 'remote-server'
remote_port = 80

transport.request_port_forward('', local_port, remote_host, remote_port)
```

## 常见问题

### 1. "No existing session" 错误
- 确保已成功调用 connect()
- 检查网络连接
- 验证认证凭据

### 2. 主机密钥验证失败
- 使用 set_missing_host_key_policy()
- 或手动添加主机密钥到 known_hosts

### 3. 编码问题
- 使用 decode('utf-8', errors='ignore') 处理非 UTF-8 输出

## 参考资源

- Paramiko 官方文档: http://docs.paramiko.org/
- GitHub 仓库: https://github.com/paramiko/paramiko
