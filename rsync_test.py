import socket

def check_rsync(ip, port=873):
    try:
        sock = socket.socket()
        sock.settimeout(5)
        sock.connect((ip, port))
        
        # 发送 RSync 协议握手
        sock.send(b"@RSYNCD: 31.0\n")
        response = sock.recv(1024)
        
        if b"RSYNCD" in response:
            print(f"[+] {ip}:{port} Rsync 服务开启")
            # 列出模块
            sock.send(b"\n")
            modules = sock.recv(4096).decode(errors='ignore')
            print(f"[+] 可用模块:\n{modules}")
        else:
            print(f"[-] {ip}:{port} 非 Rsync 服务")
        sock.close()
    except Exception as e:
        print(f"[!] 连接失败: {e}")

check_rsync("10.44.154.12")
