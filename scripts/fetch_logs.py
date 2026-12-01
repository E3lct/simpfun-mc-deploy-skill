#!/usr/bin/env python3
"""
通过 SFTP 拉取简幻欢服务器诊断信息（根目录文件、start.sh、server.properties、
logs/latest.log 末尾以及最新 crash-report），供 AI Agent 快速定位开服报错。

用法示例:
    python scripts/fetch_logs.py \
        --host sfe4-connect.simpfun.cn \
        --port 2097 \
        --user sfe1234567.abcdef12 \
        --password your_password \
        --tail 120
"""

import argparse
import paramiko


def read_remote_text(sftp: paramiko.SFTPClient, path: str, max_bytes: int = 256 * 1024) -> str | None:
    try:
        st = sftp.stat(path)
        with sftp.open(path, "rb") as fp:
            if st.st_size > max_bytes:
                fp.seek(st.st_size - max_bytes)
            data = fp.read()
        return data.decode("utf-8", errors="replace")
    except FileNotFoundError:
        return None
    except IOError:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Simpfun Minecraft server logs & crash reports via SFTP.")
    parser.add_argument("--host", required=True, help="Simpfun SFTP host")
    parser.add_argument("--port", type=int, required=True, help="Simpfun SFTP port")
    parser.add_argument("--user", required=True, help="Simpfun SFTP username")
    parser.add_argument("--password", required=True, help="Simpfun SFTP password")
    parser.add_argument("--tail", type=int, default=120, help="Lines to show from logs/latest.log (default: 120)")
    args = parser.parse_args()

    transport = paramiko.Transport((args.host, args.port))
    transport.connect(username=args.user, password=args.password)
    sftp = paramiko.SFTPClient.from_transport(transport)

    try:
        print("=== ROOT FILES ===")
        for entry in sorted(sftp.listdir_attr("."), key=lambda x: x.filename):
            print(f"{entry.filename:<35} {entry.st_size:>12} bytes")

        start_sh = read_remote_text(sftp, "start.sh")
        if start_sh is not None:
            print("\n=== start.sh ===")
            has_crlf = "\r\n" in start_sh
            print(f"[CRLF detected: {has_crlf}]")
            print(start_sh.strip())

        props = read_remote_text(sftp, "server.properties")
        if props is not None:
            print("\n=== server.properties (key fields) ===")
            keys = ("server-port=", "online-mode=", "white-list=", "max-players=", "view-distance=", "simulation-distance=", "motd=")
            for line in props.splitlines():
                if line.startswith(keys):
                    print(line)

        eula = read_remote_text(sftp, "eula.txt")
        if eula is not None:
            print(f"\n=== eula.txt ===\n{eula.strip()}")

        latest = read_remote_text(sftp, "logs/latest.log")
        if latest is not None:
            lines = latest.splitlines()
            print(f"\n=== logs/latest.log (last {min(args.tail, len(lines))} / {len(lines)} lines) ===")
            print("\n".join(lines[-args.tail:]))
        else:
            print("\n=== logs/latest.log ===\n[Not found]")

        try:
            crashes = [f for f in sftp.listdir_attr("crash-reports") if f.filename.endswith(".txt")]
            if crashes:
                newest = max(crashes, key=lambda x: x.st_mtime)
                print(f"\n=== Latest crash-report: crash-reports/{newest.filename} ===")
                content = read_remote_text(sftp, f"crash-reports/{newest.filename}", max_bytes=64 * 1024)
                if content:
                    print("\n".join(content.splitlines()[:100]))
        except IOError:
            pass
    finally:
        sftp.close()
        transport.close()


if __name__ == "__main__":
    main()
