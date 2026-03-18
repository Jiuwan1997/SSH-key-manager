#!/usr/bin/env python3
"""
SSH密钥生成模块
支持生成 RSA 和 Ed25519 类型的 SSH 密钥
"""

import os
import sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, ed25519
from cryptography.hazmat.backends import default_backend


def generate_key(args):
    """生成SSH密钥对"""
    output_dir = Path(args.output_dir).expanduser()
    output_dir.mkdir(mode=0o700, exist_ok=True)
    
    private_key_path = output_dir / args.name
    public_key_path = output_dir / f"{args.name}.pub"
    
    # 检查文件是否已存在
    if private_key_path.exists() and not args.overwrite:
        print(f"错误: 私钥文件已存在: {private_key_path}")
        print("使用 --overwrite 参数覆盖")
        return 1
    
    if public_key_path.exists() and not args.overwrite:
        print(f"错误: 公钥文件已存在: {public_key_path}")
        print("使用 --overwrite 参数覆盖")
        return 1
    
    print(f"正在生成 {args.type} 类型的 SSH 密钥...")
    
    try:
        if args.type == "rsa":
            # 生成 RSA 密钥
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=args.bits,
                backend=default_backend()
            )
        elif args.type == "ed25519":
            # 生成 Ed25519 密钥
            private_key = ed25519.Ed25519PrivateKey.generate()
        else:
            print(f"错误: 不支持的密钥类型: {args.type}")
            return 1
        
        # 序列化私钥 (PEM格式, OpenSSH兼容)
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.OpenSSH,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        # 获取公钥
        public_key = private_key.public_key()
        
        # 序列化公钥 (OpenSSH格式)
        public_openssh = public_key.public_bytes(
            encoding=serialization.Encoding.OpenSSH,
            format=serialization.PublicFormat.OpenSSH
        )
        
        # 添加注释
        if args.comment:
            public_openssh = public_openssh + b" " + args.comment.encode("utf-8")
        
        # 写入私钥
        with open(private_key_path, "wb") as f:
            f.write(private_pem)
        os.chmod(private_key_path, 0o600)
        print(f"私钥已保存: {private_key_path}")
        
        # 写入公钥
        with open(public_key_path, "wb") as f:
            f.write(public_openssh + b"\n")
        os.chmod(public_key_path, 0o644)
        print(f"公钥已保存: {public_key_path}")
        
        print("\n密钥生成成功!")
        print(f"指纹: {_get_fingerprint(public_openssh)}")
        
        return 0
        
    except Exception as e:
        print(f"错误: 生成密钥失败: {e}")
        return 1


def _get_fingerprint(public_key_bytes):
    """获取SSH密钥指纹(简单实现)"""
    import hashlib
    import base64
    
    # 从OpenSSH格式中提取密钥部分
    parts = public_key_bytes.split(b" ")
    if len(parts) < 2:
        return "unknown"
    
    key_data = base64.b64decode(parts[1])
    sha256_hash = hashlib.sha256(key_data).digest()
    fingerprint = base64.b64encode(sha256_hash).decode("utf-8").rstrip("=")
    return f"SHA256:{fingerprint}"


if __name__ == "__main__":
    print("此模块应由 ssh_key_manager.py 调用")
    sys.exit(1)
