"""
FOFA API 批量查询脚本
查询域名或IP相关资产
"""

import requests
import base64
import openpyxl
import time
import os

# FOFA API配置
EMAIL = "your_email@example.com"  # 替换为你的FOFA邮箱
API_KEY = "your_api_key_here"    # 替换为你的FOFA API Key
BASE_URL = "https://fofa.info/api/v1/search/all"

def get_fofa_info():
    """获取FOFA用户信息（包含积分）"""
    url = "https://fofa.info/api/v1/info/my"
    params = {
        "email": EMAIL,
        "key": API_KEY
    }
    try:
        response = requests.get(url, params=params, timeout=30)
        if response.status_code != 200:
            print(f"  HTTP错误: {response.status_code}, 响应: {response.text[:200]}")
            return None
        
        data = response.json()
        if data.get("error"):
            print(f"  获取用户信息失败: {data.get('errmsg', data)}")
            return None
        return data
    except Exception as e:
        print(f"  请求错误: {e}")
        return None

def check_credits():
    """检查积分是否足够（需要>=30060）"""
    MIN_CREDITS = 30060
    info = get_fofa_info()
    if info is None:
        print("[!] 无法获取账户信息，跳过积分检查...")
        return True  # 无法获取时继续执行
    
    # 根据FOFA官方API文档解析字段
    username = info.get("username", "")
    email = info.get("email", "")
    vip_level = info.get("vip_level", 0)
    isvip = info.get("isvip", False)
    # 积分字段：fcoin
    fofa_point = info.get("fofa_point", 0)
    
    print(f"[FOFA账户信息] 用户: {username}({email}), VIP等级: {vip_level}, 是否VIP: {isvip}, F币积分: {fofa_point}")
    
    if fofa_point < MIN_CREDITS:
        print(f"[!] 积分不足 {MIN_CREDITS}，当前积分: {fofa_point}")
        print(f"    查询已停止，请充值后再试。")
        return False
    
    print(f"[√] 积分充足 ({fofa_point} >= {MIN_CREDITS})，开始查询...")
    return True

def search_fofa(query_str, page=1, size=10000, fields="ip,port,domain,link,country_name,region,city,org,server,protocol,title"):
    """查询FOFA"""
    params = {
        "email": EMAIL,
        "key": API_KEY,
        "qbase64": base64.b64encode(query_str.encode()).decode(),
        "page": page,
        "size": size,
        "fields": fields,
        "full":"true"
    }
    
    try:
        response = requests.get(BASE_URL, params=params, timeout=600)
        
        if response.status_code != 200:
            print(f"  HTTP错误: {response.status_code}")
            return [], 0
        
        try:
            data = response.json()
        except:
            print(f"  JSON解析错误，响应内容: {response.text[:200]}")
            return [], 0
        
        if data.get("error"):
            print(f"  API错误: {data.get('errmsg', data)}")
            return [], 0
        
        results = data.get("results", [])
        size = data.get("size", 0)
        print(f"  获取 {len(results)} 条结果")
        # 记录查询语句
        if len(results) == 10000:
            with open('fofa_10000.txt', 'a', encoding='utf-8') as f:
                f.write(query_str + "\n\n")
        
        return results, size
    except Exception as e:
        print(f"  请求错误: {e}")
        return [], 0

def parse_fofa_result(results):
    """解析FOFA结果"""
    parsed = []
    for item in results:
        # 根据fields顺序解析：ip,port,domain,link,country_name,region,city,org,server,protocol,title
        parsed.append({
            'ip': item[0] if len(item) > 0 else '',
            'port': item[1] if len(item) > 0 else '',
            'domain': item[2] if len(item) > 0 else '',
            'link': item[3] if len(item) > 0 else '',
            'country_name': item[4] if len(item) > 0 else '',
            'region': item[5] if len(item) > 0 else '',
            'city': item[6] if len(item) > 0 else '',
            'org': item[7] if len(item) > 0 else '',
            'server': item[8] if len(item) > 0 else '',
            'protocol': item[9] if len(item) > 0 else '',
            'title':item[10] if len(item) > 0 else ''
        })
    return parsed

def read_targets(filepath):
    """读取查询目标"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def append_to_txt(assets, filename='fofa_result.txt'):
    """追加写入文本文件"""
    with open(filename, 'a', encoding='utf-8') as f:
        for asset in assets:
            f.write(f"{asset.get('ip')},{asset.get('port')},{asset.get('domain')},{asset.get('link')},{asset.get('country_name')},{asset.get('region')}{asset.get('city')}{asset.get('org')}{asset.get('server')},{asset.get('protocol')},{asset.get('title')}\n")
        f.flush()

def save_to_excel(data, filename):
    """保存到Excel"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "FOFA查询结果"
    ws.append(['IP地址', '端口', '域名', 'URL链接', '国家', '省', '城市', '运营商','产品信息','协议','网站标题'])
    
    for row in data:
        ws.append([
            row['ip'], row['port'], row['domain'],
            row['link'], row['country_name'], row['region'], row['city'],
            row['org'], row['server'],row['protocol'],row['title']
        ])
    
    wb.save(filename)
    print(f"Excel结果已保存到: {filename}")

def filter_mail_assets(results):
    """剔除域名包含mail、smtp、imap、pop3的数据"""
    exclude_keywords = ['mail.', 'smtp.', 'imap.', 'pop3.', 'gov.cn']
    filtered = []
    removed_count = 0
    
    for r in results:
        # domain = str(r.get('domain', '')).lower()
        host = str(r.get('link', '')).lower()
        
        if not any(kw in host for kw in exclude_keywords):
            filtered.append(r)
        else:
            removed_count += 1
    
    print(f"  过滤掉 {removed_count} 条邮件相关记录")
    return filtered

def main():
    # 先检查积分
    if not check_credits():
        return
    
    targets = read_targets('ip.txt')
    print(f"共读取 {len(targets)} 个查询目标")
    
    # 清空结果文件
    with open('fofa_result.txt', 'w', encoding='utf-8') as f:
        f.write('')
    with open('fofa_10000.txt', 'w', encoding='utf-8') as f:
        f.write('')
    
    # 构建查询语句 - 使用domain查询
    all_results = []
    
    # 每批查询
    batch_size = 30  # FOFA API限制，每批少量查询更稳定
    fields = "ip,port,domain,link,country_name,region,city,org,server,protocol,title"
    
    for i in range(0, len(targets), batch_size):
        batch = targets[i:i+batch_size]
        batch_num = i // batch_size + 1
        total_batches = (len(targets) + batch_size - 1) // batch_size
        print(f"\n查询第 {batch_num}/{total_batches} 批 ({len(batch)} 个目标)...")
        
        # 使用domain字段查询
        queries = [f'ip="{t}"' for t in batch]
        # queries = [f'domain="{t}"' for t in batch]
        query_str = " || ".join(queries)
        
        results, size = search_fofa(query_str, fields=fields)
        
        if results:
            parsed = parse_fofa_result(results)
            append_to_txt(parsed)
            all_results.extend(parsed)
            print(f"  本批获取 {len(parsed)} 条记录")

        
        time.sleep(2)  # 避免请求过快
    
    # 保存Excel
    if all_results:
        # 确保所有字段都是字符串
        for row in all_results:
            for key, value in row.items():
                if isinstance(value, list):
                    row[key] = ','.join(str(x) for x in value)
                elif not isinstance(value, str):
                    row[key] = str(value) if value is not None else ''
        
        # 过滤掉邮件相关域名
        filtered_results = filter_mail_assets(all_results)
        
        save_to_excel(filtered_results, 'fofa_batch_result.xlsx')
        print(f"\n共查询到 {len(filtered_results)} 条资产记录（已过滤邮件域名）")
        
        xlsx_path = os.path.abspath('fofa_batch_result.xlsx')
        os.startfile(xlsx_path)
    else:
        print("未查询到任何结果")

if __name__ == "__main__":
    main()
