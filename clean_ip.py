import re

# 读取文件
with open('ip.txt', 'r', encoding='utf-8') as f:
    lines = f.read().splitlines()

def clean_url(url):
    """去除末尾的:80或:443（必须是完整端口，不能是6443等）"""
    if url.endswith(':80'):
        return url[:-3]
    if url.endswith(':443'):
        return url[:-4]
    return url

# 定义要删除的模式
patterns_to_remove = ['mail.', 'smtp.', 'imap.', 'pop3.']

# 清洗并去重
cleaned = []
for line in lines:
    line = line.strip()
    if not line:
        continue
    
    # 检查是否包含要删除的模式
    should_remove = False
    for pattern in patterns_to_remove:
        if pattern in line:
            should_remove = True
            break
    
    if not should_remove:
        cleaned.append(clean_url(line))

unique = sorted(set(cleaned))

# 写入文件
with open('ip.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(unique) + '\n')

print(f'原始行数: {len(lines)}')
print(f'去重后: {len(unique)}')

# 显示被删除的模式统计
print(f'已删除包含以下模式的IP: {", ".join(patterns_to_remove)}')