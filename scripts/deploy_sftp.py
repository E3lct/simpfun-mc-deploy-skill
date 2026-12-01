#!/usr/bin/env python3
"""
Simpfun (简幻欢) Minecraft 整合包通用瘦身打包、SFTP 上传与 start.sh 自动生成脚本。

用法示例:
    python scripts/deploy_sftp.py \
        --local-dir "D:\\Downloads\\MyModpackServer" \
        --host sfe4-connect.simpfun.cn \
        --port 2097 \
        --user sfe1234567.abcdef12 \
        --password your_password \
        --java 21 \
        --jar server.jar
"""

import argparse
import glob
import os
import tempfile
import time
import zipfile
import paramiko


DEFAULT_EXCLUDE_TOP = {
    "运行环境",
    "jre",
    "jdk",
    "runtime",
    ".git",
    "__pycache__",
}


def detect_launch_mode(src_dir: str, jar_arg: str | None, unix_args_arg: str | None) -> tuple[str, str]:
    """Return ('jar', filename) or ('unix_args', relative_path)."""
    if unix_args_arg:
        return "unix_args", unix_args_arg.lstrip("@").replace("\\", "/")
    if jar_arg:
        return "jar", jar_arg

    # Prefer Forge / NeoForge 1.18+ unix_args.txt when no explicit --jar is set
    patterns = [
        os.path.join(src_dir, "libraries", "net", "neoforged", "neoforge", "*", "unix_args.txt"),
        os.path.join(src_dir, "libraries", "net", "minecraftforge", "forge", "*", "unix_args.txt"),
    ]
    for pattern in patterns:
        matches = sorted(glob.glob(pattern))
        if matches:
            rel = os.path.relpath(matches[-1], src_dir).replace("\\", "/")
            return "unix_args", rel

    # Fallback to common launcher jars (avoid minecraft-server.jar when launcher jar exists)
    for candidate in ("server.jar", "fabric-server-launch.jar", "quilt-server-launch.jar", "paper.jar", "purpur.jar"):
        if os.path.isfile(os.path.join(src_dir, candidate)):
            return "jar", candidate

    return "jar", "server.jar"


def build_start_sh(
    zip_name: str,
    java_ver: int,
    launch_mode: str,
    launch_target: str,
    xms: str,
    extra_args: str,
) -> str:
    java_var = f"${{openjdk{java_ver}}}"
    extra = f" {extra_args.strip()}" if extra_args.strip() else ""
    if launch_mode == "unix_args":
        launch_suffix = f'@{launch_target} nogui'
    else:
        launch_suffix = f'-jar "{launch_target}" nogui'
    return f"""#!/bin/bash

# 启动变量说明，修改前务必查看
# https://www.yuque.com/simpfun/sfe/startup

openjdk8="/usr/bin/jdk/jdk1.8.0_361/bin/java"
openjdk11="/usr/bin/jdk/jdk-11.0.18/bin/java"
openjdk17="/usr/bin/jdk/jdk-17.0.6/bin/java"
openjdk19="/usr/bin/jdk/jdk-19.0.2/bin/java"
openjdk21="/usr/bin/jdk/jdk-21.0.2/bin/java"
openjdk25="/usr/bin/jdk/jdk-25.0.2/bin/java"

maxmem=$((SERVER_MEMORY - 1000))

if [ -f "{zip_name}" ]; then
    echo "[部署] 检测到 {zip_name}，开始解压..."
    if command -v unzip >/dev/null 2>&1; then
        unzip -oq "{zip_name}" && rm -f "{zip_name}"
    else
        jar_bin="${{openjdk{java_ver}%/java}}/jar"
        "${{jar_bin}}" xf "{zip_name}" && rm -f "{zip_name}"
    fi
    echo "[部署] 解压完成并已清理压缩包。"
fi

if [ -n "${{SERVER_PORT:-}}" ] && [ -f "server.properties" ]; then
    sed -i "s/^server-port=.*/server-port=${{SERVER_PORT}}/" server.properties
fi

exec {java_var} -server -Xms{xms} -Xmx${{maxmem}}M -XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 -XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC -Dfile.encoding=UTF-8{extra} {launch_suffix}
"""


def pack_server_dir(src_dir: str, dst_zip: str, exclude_top: set[str]) -> int:
    count = 0
    with zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
        for root, dirs, files in os.walk(src_dir):
            rel_root = os.path.relpath(root, src_dir)
            if rel_root == ".":
                dirs[:] = [d for d in dirs if d not in exclude_top]
            for filename in files:
                if rel_root == "." and (filename in exclude_top or filename.lower().endswith(".bat")):
                    continue
                full_path = os.path.join(root, filename)
                arc_name = os.path.relpath(full_path, src_dir).replace("\\", "/")
                zf.write(full_path, arc_name)
                count += 1
    return count


def upload_and_configure(
    local_zip: str,
    remote_zip: str,
    host: str,
    port: int,
    user: str,
    password: str,
    start_sh_content: str,
) -> None:
    total_size = os.path.getsize(local_zip)
    transport = paramiko.Transport((host, port))
    transport.default_window_size = 2147483647
    transport.packetizer.REKEY_BYTES = pow(2, 40)
    transport.packetizer.REKEY_PACKETS = pow(2, 40)
    transport.connect(username=user, password=password)
    sftp = paramiko.SFTPClient.from_transport(transport)

    start_ts = time.time()
    last_pct = [-1]

    def on_progress(transferred: int, total: int) -> None:
        pct = int(transferred * 100 / total)
        if pct >= last_pct[0] + 10 or transferred == total:
            last_pct[0] = pct
            elapsed = max(time.time() - start_ts, 0.1)
            speed = transferred / 1024 / 1024 / elapsed
            print(f"{pct}% ({transferred/1024/1024:.1f}/{total/1024/1024:.1f} MB) - {speed:.2f} MB/s", flush=True)

    print(f"Uploading {remote_zip} ({total_size/1024/1024:.1f} MB) to {host}:{port}...", flush=True)
    sftp.put(local_zip, remote_zip, callback=on_progress, confirm=True)

    remote_stat = sftp.stat(remote_zip)
    if remote_stat.st_size != total_size:
        raise RuntimeError(f"Upload size mismatch: remote={remote_stat.st_size}, local={total_size}")
    print(f"Upload verified: {remote_stat.st_size} bytes", flush=True)

    with sftp.open("start.sh", "wb") as fp:
        fp.write(start_sh_content.replace("\r\n", "\n").encode("utf-8"))
    sftp.chmod("start.sh", 0o755)
    print("Updated start.sh (LF + 0755) successfully.", flush=True)

    sftp.close()
    transport.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Pack, upload, and configure a Minecraft server on Simpfun.")
    parser.add_argument("--local-dir", required=True, help="Local extracted server pack directory")
    parser.add_argument("--host", required=True, help="Simpfun SFTP host")
    parser.add_argument("--port", type=int, required=True, help="Simpfun SFTP port")
    parser.add_argument("--user", required=True, help="Simpfun SFTP username")
    parser.add_argument("--password", required=True, help="Simpfun SFTP password")
    parser.add_argument("--java", type=int, default=21, choices=[8, 11, 17, 19, 21, 25], help="Java major version")
    parser.add_argument("--jar", default=None, help="Server launcher jar filename (auto-detected if omitted)")
    parser.add_argument("--unix-args", default=None, help="Forge/NeoForge unix_args.txt relative path (auto-detected if omitted)")
    parser.add_argument("--xms", default="2G", help="JVM initial heap size (default: 2G)")
    parser.add_argument("--extra-jvm-args", default="", help="Optional extra JVM flags")
    parser.add_argument("--zip-name", default="server-pack.zip", help="Remote zip filename")
    parser.add_argument("--keep-local-zip", action="store_true", help="Keep temporary local zip file")
    args = parser.parse_args()

    if not os.path.isdir(args.local_dir):
        raise SystemExit(f"Local directory not found: {args.local_dir}")

    launch_mode, launch_target = detect_launch_mode(args.local_dir, args.jar, args.unix_args)
    print(f"Detected launch mode: {launch_mode} -> {launch_target}", flush=True)

    tmp_zip = os.path.join(tempfile.gettempdir(), args.zip_name)
    print(f"Packing {args.local_dir} -> {tmp_zip} ...", flush=True)
    file_count = pack_server_dir(args.local_dir, tmp_zip, DEFAULT_EXCLUDE_TOP)
    print(f"Packed {file_count} files ({os.path.getsize(tmp_zip)/1024/1024:.1f} MB)", flush=True)

    start_sh = build_start_sh(args.zip_name, args.java, launch_mode, launch_target, args.xms, args.extra_jvm_args)
    try:
        upload_and_configure(tmp_zip, args.zip_name, args.host, args.port, args.user, args.password, start_sh)
    finally:
        if not args.keep_local_zip and os.path.exists(tmp_zip):
            os.remove(tmp_zip)


if __name__ == "__main__":
    main()
