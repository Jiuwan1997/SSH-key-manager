#!/usr/bin/env python3
"""
SSH公钥部署模块
用于将公钥部署到远程主机的 authorized_keys 文件
"""

import sys
from pathlib import Path
import paramiko


def deploy_key(args):
    """部署公钥到远程主机"""
    public_key_path = Path(args.key).expanduser()
    
    if not public_key_path.exists():
        print(f"错误: 公钥文件不存在: {public_key_path}")
        return 1
    
    # 读取公钥内容
    with open(public_key_path, "r") as f:
        public_key = f.read().strip()
    
    # 解析主机地址
    if "@" in args.host:
        username, hostname = args.host.split("@", 1)
    else:
        username = "root"
        hostname = args.host
    
    print(f"正在连接到 {username}@{hostname}:{args.port}...")
    
    try:
        # 创建SSH客户端
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        # 连接到远程主机
        connect_kwargs = {
            "hostname": hostname,
            "port": args.port,
            "username": username,
            "timeout": 10
        }
        
        if args.password:
            connect_kwargs["password"] = args.password
        else:
            # 尝试使用密钥认证
            connect_kwargs["look_for_keys"] = True
        
        ssh.connect(**connect_kwargs)
        print("连接成功!")
        
        # 检查 .ssh 目录是否存在
        stdin, stdout, stderr = ssh.exec_command("mkdir -p ~/.ssh && chmod 700 ~/.ssh")
        stdout.channel.recv_exit_status()
        
        # 检查公钥是否已存在
        check_cmd = f'grep -qF "{public_key}" ~/.ssh/authorized_keys 2>/dev/null'
        stdin, stdout, stderr = ssh.exec_command(check_cmd)
        key_exists = stdout.channel.recv_exit_status() == 0
        
        if key_exists:
            print("公钥已在远程主机上，无需重复添加")
        else:
            # 添加公钥到 authorized_keys
            append_cmd = f'echo "{public_key}" >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys'
            stdin, stdout, stderr = ssh.exec_command(append_cmd)
            exit_status = stdout.channel.recv_exit_status()
            
            if exit_status == 0:
                print("公钥部署成功!")
            else:
                print(f"错误: 部署公钥失败: {stderr.read().decode()}")
                return 1
        
        ssh.close()
        return 0
        
    except paramiko.AuthenticationException:
        print("错误: 认证失败，请检查用户名/密码或密钥")
        return 1
    except paramiko.SSHException as e:
        print(f"错误: SSH连接失败: {e}")
        return 1
    except Exception as e:
        print(f"错误: 部署密钥失败: {e}")
        return 1


if __name__ == "__main__":
    print("此模块应由 ssh_key_manager.py 调用")
    sys.exit(1)
