import idna
from urllib.parse import urlsplit
import tldextract
from concurrent.futures import ThreadPoolExecutor
import re

def encode_punycode(url):
    """将中文域名转换为punycode编码"""
    url = url.strip()
    if not url:
        return ''
    try:
        # 检测是否包含中文字符
        if re.search(r'[\u4e00-\u9fff]', url):
            # 处理URL
            if url.startswith(('http://', 'https://')):
                parsed = urlsplit(url)
                if re.search(r'[\u4e00-\u9fff]', parsed.netloc):
                    encoded = idna.encode(parsed.netloc, uts46=True).decode('ascii')
                    return url.replace(parsed.netloc, encoded)
            else:
                return idna.encode(url, uts46=True).decode('ascii')
    except:
        pass
    return url

def extract_domain(url):
    """提取主域名"""
    if not url or url == '\n':
        return '\n'
    processed_url = encode_punycode(url)
    if not processed_url:
        return '\n'
    domain_info = extractor(processed_url)
    return domain_info.registered_domain + "\n"

def extract_subdomain(url):
    """提取子域名（包含主域名）"""
    if not url or url == '\n':
        return '\n'
    processed_url = encode_punycode(url)
    if not processed_url:
        return '\n'
    domain_info = extractor(processed_url)
    # 子域名 = subdomain + 注册域名
    subdomain = domain_info.subdomain
    registered = domain_info.registered_domain
    if subdomain:
        return subdomain + '.' + registered + "\n"
    return registered + "\n"

if __name__ == "__main__":
    # 优化1: TLDExtract 实例移到循环外（关键优化）
    extractor = tldextract.TLDExtract()
    
    # 优化2: 批量读取
    with open("ip.txt", "r", encoding="utf-8") as fp:
        urls = fp.read().splitlines()
    
    print(f"共 {len(urls)} 条URL，开始处理...")
    
    # 优化3: 使用多线程并行处理
    THREADS = 20  # 线程数
    
    # 提取主域名
    print("正在提取主域名...")
    with ThreadPoolExecutor(max_workers=THREADS) as executor:
        results = list(executor.map(extract_domain, urls))
    
    # 写入主域名结果
    with open("out.txt", "w", encoding="utf-8") as fp:
        fp.writelines(results)
    
    # 提取子域名
    print("正在提取子域名...")
    with ThreadPoolExecutor(max_workers=THREADS) as executor:
        subdomain_results = list(executor.map(extract_subdomain, urls))
    
    # 写入子域名结果
    # with open("out_subdomain.txt", "w", encoding="utf-8") as fp:
    #     fp.writelines(subdomain_results)
    
    # 去重并保存子域名
    unique_subdomains = set(s for s in subdomain_results if s != '\n')
    with open("out_subdomain_unique.txt", "w", encoding="utf-8") as fp:
        fp.writelines(sorted(unique_subdomains))
    
    # 统计
    valid_count = sum(1 for r in results if r != '\n')
    subdomain_count = sum(1 for s in subdomain_results if s != '\n')
    unique_count = len(unique_subdomains)
    print(f"处理完成！")
    print(f"  有效主域名: {valid_count} 条")
    print(f"  有效子域名: {subdomain_count} 条")
    print(f"  去重后子域名: {unique_count} 条")