import re
import os

def sanitize_api_keys(filename, output_filename):
    """创建脱敏副本"""
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替换所有API_KEY值为脱敏值
    content = re.sub(r'API_KEY = \"[^\"]+\"', 'API_KEY = "your_api_key_here"', content)
    content = re.sub(r'EMAIL = \"[^\"]+\"', 'EMAIL = "your_email@example.com"', content)
    
    with open(output_filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f'创建 {output_filename} 成功')

# 处理包含敏感信息的文件
files_to_sanitize = [
    ('fofa_search_domain.py', 'fofa_search_domain_safe.py'),
    ('zoomeye_batch_search_domain.py', 'zoomeye_batch_search_domain_safe.py'),
    ('zoomeye_batch_search_icp.py', 'zoomeye_batch_search_icp_safe.py'),
    ('test_fields.py', 'test_fields_safe.py')
]

for input_file, output_file in files_to_sanitize:
    if os.path.exists(input_file):
        sanitize_api_keys(input_file, output_file)
    else:
        print(f'文件 {input_file} 不存在')

print('所有文件脱敏完成！')