#!/usr/bin/env python3
"""
SSH Key Manager - 主程序入口
提供SSH密钥全生命周期管理功能
"""

import argparse
import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def main():
    parser = argparse.ArgumentParser(
        description="SSH Key Manager - SSH密钥管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s generate --type ed25519 --name my_key
  %(prog)s deploy --key ~/.ssh/id_ed25519.pub --host user@remote
  %(prog)s rotate --old-key ~/.ssh/id_ed25519 --hosts host1,host2
  %(prog)s backup --key ~/.ssh/id_ed25519 --output /backup/
        """
    )
    
    subparsers = parser.add_subparsers(title="子命令", dest="command", help="可用命令")
    
    # 生成密钥子命令
    generate_parser = subparsers.add_parser("generate", help="生成新的SSH密钥对")
    generate_parser.add_argument("--type", choices=["rsa", "ed25519"], default="ed25519",
                                help="密钥类型 (默认: ed25519)")
    generate_parser.add_argument("--name", required=True, help="密钥文件名")
    generate_parser.add_argument("--comment", default="", help="密钥注释")
    generate_parser.add_argument("--bits", type=int, default=4096,
                                help="RSA密钥位数 (默认: 4096)")
    generate_parser.add_argument("--overwrite", action="store_true",
                                help="覆盖已存在的密钥")
    generate_parser.add_argument("--output-dir", default="~/.ssh",
                                help="密钥输出目录 (默认: ~/.ssh)")
    
    # 部署密钥子命令
    deploy_parser = subparsers.add_parser("deploy", help="部署公钥到远程主机")
    deploy_parser.add_argument("--key", required=True, help="公钥文件路径")
    deploy_parser.add_argument("--host", required=True, help="远程主机 (user@host)")
    deploy_parser.add_argument("--port", type=int, default=22, help="SSH端口 (默认: 22)")
    deploy_parser.add_argument("--password", help="SSH密码 (可选)")
    
    # 轮换密钥子命令
    rotate_parser = subparsers.add_parser("rotate", help="轮换SSH密钥")
    rotate_parser.add_argument("--old-key", required=True, help="旧密钥路径")
    rotate_parser.add_argument("--new-key", help="新密钥路径 (不指定则自动生成)")
    rotate_parser.add_argument("--hosts", required=True, help="远程主机列表 (逗号分隔)")
    rotate_parser.add_argument("--backup-old", action="store_true", help="备份旧密钥")
    
    # 备份密钥子命令
    backup_parser = subparsers.add_parser("backup", help="备份SSH密钥")
    backup_parser.add_argument("--key", required=True, help="要备份的密钥路径")
    backup_parser.add_argument("--output", required=True, help="备份输出目录")
    backup_parser.add_argument("--encrypt", action="store_true", help="加密备份")
    backup_parser.add_argument("--compress", action="store_true", help="压缩备份")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # 根据命令执行相应功能
    if args.command == "generate":
        from key_generator import generate_key
        return generate_key(args)
    elif args.command == "deploy":
        from key_deploy import deploy_key
        return deploy_key(args)
    elif args.command == "rotate":
        from key_rotate import rotate_key
        return rotate_key(args)
    elif args.command == "backup":
        from key_backup import backup_key
        return backup_key(args)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
