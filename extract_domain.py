import re

with open('fofa_10000.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# 提取所有域名
domains = re.findall(r'domain="([^"]+)"', content)

# 去重并排序
unique_domains = sorted(set(domains))

# 写入 ip.txt
with open('ip.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(unique_domains) + '\n')

print(f'提取到 {len(domains)} 个域名，去重后 {len(unique_domains)} 个')
