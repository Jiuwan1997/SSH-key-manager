#!/usr/bin/env python3
"""
SSH密钥管理工具
一键生成、部署、管理SSH密钥
"""

import os
import json
import subprocess
import base64
import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import click

# 配置
CONFIG_DIR = Path.home() / ".ssh"
CONFIG_FILE = CONFIG_DIR / "key-manager.json"
BACKUP_DIR = CONFIG_DIR / "key-backups"


def get_fernet(password: str, salt: bytes) -> Fernet:
    """从密码和盐值生成Fernet加密对象"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return Fernet(key)


def load_config() -> dict:
    """加载配置文件"""
    if not CONFIG_FILE.exists():
        return {"keys": [], "version": "1.0"}
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"keys": [], "version": "1.0"}


def save_config(config: dict):
    """保存配置文件"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def find_key_by_name(keys: list, name: str) -> dict | None:
    """根据名称查找密钥"""
    for key in keys:
        if key["name"] == name:
            return key
    return None


def generate_key(name: str, comment: str = "", passphrase: str = "") -> str:
    """生成SSH密钥对"""
    key_path = CONFIG_DIR / name
    if key_path.exists():
        raise click.ClickException(f"密钥 {name} 已存在")

    args = [
        "ssh-keygen",
        "-t", "ed25519",
        "-f", str(key_path),
        "-C", comment or name,
        "-N", passphrase
    ]

    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        raise click.ClickException(f"生成密钥失败: {result.stderr}")

    return str(key_path)


def deploy_key(key_path: str, host: str, port: int = 22):
    """部署公钥到远程服务器"""
    pub_key_path = f"{key_path}.pub"
    if not os.path.exists(pub_key_path):
        raise click.ClickException(f"公钥文件不存在: {pub_key_path}")

    args = [
        "ssh-copy-id",
        "-i", pub_key_path,
        "-p", str(port),
        host
    ]

    click.echo(f"正在部署密钥到 {host}:{port}...")
    result = subprocess.run(args)
    if result.returncode != 0:
        raise click.ClickException("部署密钥失败")


@click.group()
def cli():
    """SSH密钥管理工具"""
    pass


@cli.command()
@click.option("--name", "-n", required=True, help="密钥名称")
@click.option("--comment", "-c", default="", help="密钥备注")
@click.option("--tags", "-t", multiple=True, help="标签（可多次使用）")
@click.option("--passphrase", prompt=False, hide_input=False, default="", help="密钥密码（可选）")
def generate(name: str, comment: str, tags: tuple, passphrase: str):
    """生成新的SSH密钥"""
    config = load_config()
    
    if find_key_by_name(config["keys"], name):
        raise click.ClickException(f"密钥名称 {name} 已存在")

    click.echo(f"正在生成密钥 {name}...")
    key_path = generate_key(name, comment, passphrase)
    
    # 读取公钥
    pub_key_path = f"{key_path}.pub"
    with open(pub_key_path, "r") as f:
        pub_key = f.read().strip()
    
    # 保存到配置
    key_info = {
        "name": name,
        "comment": comment,
        "tags": list(tags),
        "public_key": pub_key,
        "created_at": datetime.now().isoformat(),
        "passphrase_protected": bool(passphrase)
    }
    config["keys"].append(key_info)
    save_config(config)
    
    click.secho(f"✅ 密钥生成成功: {key_path}", fg="green")
    click.echo(f"公钥: {pub_key}")


@cli.command()
@click.option("--name", "-n", required=True, help="密钥名称")
@click.option("--host", "-h", required=True, help="远程主机 (user@host)")
@click.option("--port", "-p", default=22, help="SSH端口")
def deploy(name: str, host: str, port: int):
    """部署密钥到远程服务器"""
    config = load_config()
    key_info = find_key_by_name(config["keys"], name)
    
    if not key_info:
        raise click.ClickException(f"未找到密钥: {name}")
    
    key_path = CONFIG_DIR / name
    deploy_key(str(key_path), host, port)
    click.secho(f"✅ 密钥 {name} 已成功部署到 {host}:{port}", fg="green")


@cli.command(name="list")
@click.option("--tags", "-t", multiple=True, help="按标签筛选")
def list_keys(tags: tuple):
    """列出所有密钥"""
    config = load_config()
    
    if not config["keys"]:
        click.echo("暂无密钥")
        return
    
    # 筛选
    keys = config["keys"]
    if tags:
        tag_set = set(tags)
        keys = [k for k in keys if tag_set.intersection(set(k.get("tags", [])))]
    
    for idx, key in enumerate(keys, 1):
        click.echo()
        click.secho(f"[{idx}] {key['name']}", fg="cyan", bold=True)
        click.echo(f"    备注: {key.get('comment', '-')}")
        click.echo(f"    标签: {', '.join(key.get('tags', [])) or '-'}")
        click.echo(f"    创建时间: {key['created_at'][:19]}")
        click.echo(f"    密码保护: {'是' if key.get('passphrase_protected') else '否'}")
        click.echo(f"    公钥: {key['public_key'][:60]}...")


@cli.command()
@click.option("--name", "-n", required=True, help="密钥名称")
@click.option("--comment", "-c", help="新备注")
@click.option("--add-tag", multiple=True, help="添加标签")
@click.option("--remove-tag", multiple=True, help="移除标签")
def edit(name: str, comment: str | None, add_tag: tuple, remove_tag: tuple):
    """编辑密钥信息"""
    config = load_config()
    key_info = find_key_by_name(config["keys"], name)
    
    if not key_info:
        raise click.ClickException(f"未找到密钥: {name}")
    
    if comment is not None:
        key_info["comment"] = comment
    
    tags = set(key_info.get("tags", []))
    tags.update(add_tag)
    tags.difference_update(remove_tag)
    key_info["tags"] = list(tags)
    
    save_config(config)
    click.secho(f"✅ 密钥 {name} 已更新", fg="green")


@cli.command()
@click.option("--name", "-n", required=True, help="密钥名称")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True, help="备份加密密码")
@click.option("--output", "-o", help="输出文件路径（可选）")
def backup(name: str, password: str, output: str | None):
    """加密备份密钥"""
    config = load_config()
    key_info = find_key_by_name(config["keys"], name)
    
    if not key_info:
        raise click.ClickException(f"未找到密钥: {name}")
    
    # 读取私钥和公钥
    priv_path = CONFIG_DIR / name
    pub_path = CONFIG_DIR / f"{name}.pub"
    
    if not priv_path.exists():
        raise click.ClickException(f"私钥文件不存在: {priv_path}")
    
    with open(priv_path, "rb") as f:
        priv_key_data = f.read()
    
    pub_key_data = b""
    if pub_path.exists():
        with open(pub_path, "rb") as f:
            pub_key_data = f.read()
    
    # 准备备份数据
    backup_data = {
        "key_info": key_info,
        "private_key": base64.b64encode(priv_key_data).decode(),
        "public_key": base64.b64encode(pub_key_data).decode(),
        "backup_time": datetime.now().isoformat()
    }
    
    backup_json = json.dumps(backup_data).encode()
    
    # 加密
    salt = os.urandom(16)
    fernet = get_fernet(password, salt)
    encrypted = fernet.encrypt(backup_json)
    
    # 保存
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    if not output:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output = str(BACKUP_DIR / f"{name}-{timestamp}.enc")
    
    with open(output, "wb") as f:
        f.write(salt + b"|" + encrypted)
    
    click.secho(f"✅ 备份已保存到: {output}", fg="green")


@cli.command()
@click.option("--file", "-f", required=True, help="备份文件路径")
@click.option("--password", prompt=True, hide_input=True, help="解密密码")
@click.option("--force", is_flag=True, help="覆盖已存在的密钥")
def restore(file: str, password: str, force: bool):
    """从备份恢复密钥"""
    # 读取备份文件
    with open(file, "rb") as f:
        data = f.read()
    
    salt, encrypted = data.split(b"|", 1)
    
    try:
        fernet = get_fernet(password, salt)
        decrypted = fernet.decrypt(encrypted)
        backup_data = json.loads(decrypted.decode())
    except Exception:
        raise click.ClickException("解密失败，请检查密码是否正确")
    
    key_info = backup_data["key_info"]
    name = key_info["name"]
    
    priv_path = CONFIG_DIR / name
    pub_path = CONFIG_DIR / f"{name}.pub"
    
    if priv_path.exists() and not force:
        raise click.ClickException(f"密钥 {name} 已存在，使用 --force 覆盖")
    
    # 写入密钥文件
    with open(priv_path, "wb") as f:
        f.write(base64.b64decode(backup_data["private_key"]))
    os.chmod(priv_path, 0o600)
    
    if backup_data["public_key"]:
        with open(pub_path, "wb") as f:
            f.write(base64.b64decode(backup_data["public_key"]))
    
    # 更新配置
    config = load_config()
    existing = find_key_by_name(config["keys"], name)
    if existing:
        config["keys"].remove(existing)
    config["keys"].append(key_info)
    save_config(config)
    
    click.secho(f"✅ 密钥 {name} 已恢复", fg="green")
    click.echo(f"备份时间: {backup_data['backup_time']}")


if __name__ == "__main__":
    cli()
