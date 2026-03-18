#!/usr/bin/env python3
"""
SSH密钥备份模块
用于安全地备份和恢复SSH密钥
"""

import sys
import shutil
import tarfile
from pathlib import Path
from datetime import datetime
from getpass import getpass


def backup_key(args):
    """备份SSH密钥"""
    key_path = Path(args.key).expanduser()
    pub_key_path = key_path.with_suffix(".pub")
    output_dir = Path(args.output).expanduser()
    
    # 检查密钥文件是否存在
    if not key_path.exists():
        print(f"错误: 私钥文件不存在: {key_path}")
        return 1
    
    if not pub_key_path.exists():
        print(f"警告: 公钥文件不存在: {pub_key_path}")
    
    # 创建输出目录
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成备份文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"ssh_key_{key_path.name}_{timestamp}"
    backup_path = output_dir / backup_name
    
    print(f"正在备份密钥: {key_path}")
    
    try:
        # 创建临时目录
        temp_dir = output_dir / f".temp_{backup_name}"
        temp_dir.mkdir(exist_ok=True)
        
        # 复制密钥文件到临时目录
        shutil.copy2(key_path, temp_dir / key_path.name)
        if pub_key_path.exists():
            shutil.copy2(pub_key_path, temp_dir / pub_key_path.name)
        
        # 如果需要压缩
        if args.compress:
            backup_path = backup_path.with_suffix(".tar.gz")
            with tarfile.open(backup_path, "w:gz") as tar:
                tar.add(temp_dir, arcname="")
            print(f"已创建压缩备份: {backup_path}")
        else:
            # 直接复制文件
            for file in temp_dir.iterdir():
                shutil.copy2(file, output_dir / file.name)
            print(f"已备份到: {output_dir}")
        
        # 清理临时目录
        shutil.rmtree(temp_dir)
        
        # 如果需要加密
        if args.encrypt:
            print("\n警告: 加密功能需要额外的加密库")
            print("请使用 GPG 或其他工具手动加密备份文件")
            print("示例: gpg -c {backup_path}")
        
        # 设置备份文件权限
        if backup_path.exists():
            backup_path.chmod(0o600)
        elif output_dir.exists():
            # 设置目录权限
            for file in output_dir.glob(f"*{key_path.name}*"):
                if file.is_file():
                    file.chmod(0o600)
        
        print("\n备份完成!")
        print("请将备份文件存放在安全的位置")
        
        return 0
        
    except Exception as e:
        print(f"错误: 备份失败: {e}")
        return 1


def restore_key(backup_path, output_dir):
    """从备份恢复密钥(占位函数)"""
    print("恢复功能开发中...")
    return 0


if __name__ == "__main__":
    print("此模块应由 ssh_key_manager.py 调用")
    sys.exit(1)
