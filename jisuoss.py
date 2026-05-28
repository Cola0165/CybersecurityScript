#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
极速裸桶全文件统计（不下载）
pip install aiohttp lxml tqdm
"""
import asyncio, aiohttp, ssl, time
from lxml import etree
from tqdm.asyncio import tqdm_asyncio

PAGE     = 1000
MAX_CONN = 30

def fmt_size(n: int) -> str:
    for u in ["B", "KB", "MB", "GB", "TB"]:
        if n < 1024:
            return f"{n:.2f} {u}"
        n /= 1024
    return f"{n:.2f} PB"

async def aio_stat_bucket(base_url: str) -> tuple[int, int, float]:
    base_url = base_url.rstrip("/")
    total = size = 0
    start = time.time()

    ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ssl_ctx.check_hostname = False
    ssl_ctx.verify_mode = ssl.CERT_NONE

    async with aiohttp.ClientSession(
            connector=aiohttp.TCPConnector(limit=MAX_CONN, ssl=ssl_ctx),
            timeout=aiohttp.ClientTimeout(total=30)) as sess:

        semaphore = asyncio.Semaphore(MAX_CONN)

        async def fetch_one(marker: str):
            nonlocal total, size
            async with semaphore:
                params = {"max-keys": PAGE}
                if marker:
                    params["marker"] = marker
                async with sess.get(base_url, params=params) as r:
                    xml = await r.read()

            root = etree.fromstring(xml)
            ns = {'s3': root.nsmap.get(None) or 'http://s3.amazonaws.com/doc/2006-03-01/'}
            contents = root.xpath('//s3:Contents', namespaces=ns)
            for c in contents:
                s = c.xpath('s3:Size/text()', namespaces=ns)
                if s and s[0].isdigit():
                    size += int(s[0])
            total += len(contents)

            is_trunc = root.xpath('s3:IsTruncated/text()', namespaces=ns)
            if is_trunc and is_trunc[0].lower() == 'true':
                next_marker = root.xpath('s3:NextMarker/text()', namespaces=ns)
                if not next_marker:
                    last_key = root.xpath('//s3:Contents[last()]/s3:Key/text()', namespaces=ns)
                    next_marker = last_key
                return next_marker[0] if next_marker else None
            return None

        pbar = tqdm_asyncio(total=1, desc="翻页", unit="页", dynamic_ncols=True)
        marker = ""
        while True:
            marker = await fetch_one(marker)
            pbar.set_postfix({"累计文件": f"{total:,}", "累计大小": fmt_size(size)})
            pbar.update(1)
            if marker is None:
                break
            if pbar.n >= pbar.total - 1:
                pbar.total += 5
        pbar.close()
        return total, size, time.time() - start

def main():
    url = input("Bucket 根 URL：").strip()
    if not url:
        return
    print("\n开始极速统计，不下载任何文件...")
    try:
        cnt, byte, t = asyncio.run(aio_stat_bucket(url))
    except KeyboardInterrupt:
        print("\n[!] 用户中断")
        return

    print("\n" + "━" * 50)
    print(f"📊 文件数量：{cnt:,} 条")
    print(f"📦 总大小：{fmt_size(byte)}")
    print(f"⏱️  耗时：{t:.1f} 秒")
    print("━" * 50)

if __name__ == "__main__":
    main()
