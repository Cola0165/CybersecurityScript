"""
ZoomEye API 批量查询脚本
同时查询多个企业，使用||连接企业名称
"""

import requests
import base64
import openpyxl
import time

API_KEY = "your_api_key_here"
BASE_URL = "https://api.zoomeye.org/v2/search"

def search_companies(companies, sub_type="web", pagesize=999):
    """批量查询多个企业，使用||连接"""
    headers = {
        "API-KEY": API_KEY,
        "Content-Type": "application/json"
    }
    
    # 使用||连接多个企业名称
    query_parts = [f'icp.name=="{c}"' for c in companies]
    search_query = "||".join(query_parts)
    print(f"查询语句: {search_query[:100]}...")
    
    qbase64 = base64.b64encode(search_query.encode('utf-8')).decode('utf-8')
    
    payload = {
        "qbase64": qbase64,
        "pagesize": 10000,
        "sub_type": sub_type,
        "fields": "icp.name, ip, port,domain, url,country.name,province.name,city.name, isp.name,product,service,title"
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=payload, timeout=60)
        data = response.json()
        
        if data.get('code') == 60000:
            results = []
            total = data.get('total', 0)
            print(f"  总计: {total} 条结果")
            
            for item in data.get('data', []):
                # 获取icp.name字段来判断属于哪个公司
                results.append({
                    'icp.name': item.get('icp.name', ''),
                    'ip': item.get('ip', ''),
                    'port': item.get('port', ''),
                    'domain': item.get('domain', ''),
                    'url': item.get('url', ''),
                    'country.name': item.get('country.name', ''),
                    'province.name': item.get('province.name', ''),
                    'city.name': item.get('city.name', ''),
                    'isp.name': item.get('isp.name', ''),
                    'product':item.get('product', ''),
                    'service':item.get('service', ''),
                    'title': item.get('title', '')
                })
            return results, total
        else:
            print(f"  API错误: {data.get('message')}")
            return [], 0
    except Exception as e:
        print(f"  请求错误: {e}")
        return [], 0

def read_companies(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def append_to_txt(company, assets, total, filename='d:/工作/台账/poc/zoomeye_result.txt'):
    """实时追加写入文本文件"""
    with open(filename, 'a', encoding='utf-8') as f:
        # f.write(f"\n=== {company} (总计: {total}) ===\n")
        for asset in assets:
            f.write(f"{asset.get('icp.name')},{asset.get('ip')},{asset.get('port')},{asset.get('domain')},{asset.get('url')},{asset.get('country.name')},{asset.get('province.name')},{asset.get('city.name')},{asset.get('isp.name')},{asset.get('product')},{asset.get('service')},{asset.get('title')}\n")
        f.flush()

def save_to_excel(data, filename):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "企业资产"
    ws.append([ '单位名称', 'IP地址', '端口', '域名', 'URL链接','国家','省','城市', '运营商','产品信息','协议','网站标题'])
    for row in data:
        ws.append([
            row['icp.name'], row['ip'], row['port'],
            row['domain'], row['url'],row['country.name'],row['province.name'],row['city.name'], row['isp.name'],row['product'],row['service'],row['title']
        ])
    wb.save(filename)
    print(f"Excel结果已保存到: {filename}")

def main():
    companies = read_companies('d:/工作/台账/poc/name.txt')
    print(f"共读取 {len(companies)} 个企业")
    
    # 每批查询100个企业
    batch_size = 100
    all_results = []
    
    for i in range(0, len(companies), batch_size):
        batch = companies[i:i+batch_size]
        batch_num = i // batch_size + 1
        total_batches = (len(companies) + batch_size - 1) // batch_size
        print(f"\n查询第 {batch_num}/{total_batches} 批 ({len(batch)} 个企业)...")
        
        results, total = search_companies(batch, sub_type='web', pagesize=10000)
        
        if results:
            # 按企业分组写入文本
            current_company = None
            company_assets = []
            for r in results:
                company = r.get('icp.name', '')
                if company != current_company:
                    if company_assets:
                        append_to_txt(current_company, company_assets, len(company_assets))
                    current_company = company
                    company_assets = []
                company_assets.append(r)
            if company_assets:
                append_to_txt(current_company, company_assets, len(company_assets))
            
            all_results.extend(results)
            print(f"  获取 {len(results)} 条记录")
        else:
            print(f"  未找到结果")
        
        time.sleep(3)
    
    # 保存Excel
    if all_results:
        # 确保所有字段都是字符串
        for row in all_results:
            for key, value in row.items():
                if isinstance(value, list):
                    row[key] = ','.join(str(x) for x in value)
                elif not isinstance(value, str):
                    row[key] = str(value) if value is not None else ''
        
        save_to_excel(all_results, 'zoomeye_batch_result.xlsx')
        print(f"\n共查询到 {len(all_results)} 条资产记录")
    else:
        print("未查询到任何结果")

if __name__ == "__main__":
    main()
