#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 测试修复后的ossFileList.py功能

import subprocess
import xml.etree.ElementTree as ET
import csv
import time
import argparse
import re
from pathlib import Path

def get_obs_data_via_powershell(url):
    """通过PowerShell获取OBS数据"""
    print(f"[*] 通过PowerShell获取OBS数据: {url}")
    
    try:
        # 构建PowerShell命令
        ps_command = f"""
        $url = "{url}"
        try {{
            $response = Invoke-WebRequest -Uri $url -Method GET -UseBasicParsing -TimeoutSec 30
            if ($response.StatusCode -eq 200) {{
                $response.Content
            }} else {{
                "ERROR: " + $response.StatusCode
            }}
        }} catch {{
            "ERROR: " + $_.Exception.Message
        }}
        """
        
        # 执行PowerShell命令
        result = subprocess.run(['powershell', '-Command', ps_command], 
                              capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            content = result.stdout.strip()
            
            if content.startswith("ERROR:"):
                print(f"[-] PowerShell执行失败: {content}")
                return None
            
            print(f"[+] PowerShell执行成功，获取到 {len(content)} 字节的数据")
            return content
        else:
            print(f"[-] PowerShell执行失败: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"[-] 执行PowerShell命令时发生错误: {e}")
        return None

def parse_obs_xml_and_get_info(xml_content):
    """解析OBS XML数据并返回桶信息"""
    try:
        root = ET.fromstring(xml_content)
        namespace = ''
        if root.tag.startswith("{"):
            namespace = root.tag.split('}')[0].strip('{')
        
        # 检查命名空间
        namespace = ''
        if root.tag.startswith("{"):
            namespace = root.tag.split('}')[0].strip('{')
        
        # 获取桶信息
        name = root.findtext(".//Name")
        if namespace:
            name = root.findtext(f".//{{{namespace}}}Name")
        
        # 获取MaxKeys
        maxkey = root.findtext(".//MaxKeys")
        if namespace:
            maxkey = root.findtext(f".//{{{namespace}}}MaxKeys")
        
        # 获取NextMarker
        nextmarker = root.findtext(".//NextMarker")
        if namespace:
            nextmarker = root.findtext(f".//{{{namespace}}}NextMarker")
        
        # 获取所有文件
        xpath_expr = ".//Contents"
        if namespace:
            xpath_expr = f".//{{{namespace}}}Contents"
        
        contents = root.findall(xpath_expr)
        
        # 获取所有子标签名称
        child_tags = set()
        for contents_element in root.findall(xpath_expr):
            for child_element in contents_element:
                if namespace:
                    child_tags.add(child_element.tag.replace(f"{{{namespace}}}", ""))
                else:
                    child_tags.add(child_element.tag)
        
        print(f"[+] 存储桶名称: {name}")
        print(f"[+] MaxKeys: {maxkey}")
        print(f"[+] NextMarker: {nextmarker}")
        print(f"[+] 文件数量: {len(contents)}")
        print("[+] 子标签: " + str(child_tags))
        
        return maxkey, nextmarker, child_tags, contents, namespace
        
    except ET.ParseError as e:
        print(f"[-] XML解析失败: {e}")
        return None, None, None, None
    except Exception as e:
        print(f"[-] 解析数据时发生错误: {e}")
        return None, None, None, None

def test_oss_connection():
    """测试OBS连接"""
    url = "https://zzx-idcard-pic.obs.cn-north-1.myhuaweicloud.com/?AccessKeyId=W7RGM3ZQP2DHJIR1LFBK&Expires=1779877621&Signature=iJEYU7evIRbucxq2Xm1hM1KT%2FeQ%3D"
    
    print(f"[*] 测试OBS连接: {url}")
    
    # 获取数据
    xml_content = get_obs_data_via_powershell(url)
    
    if xml_content:
        # 解析数据
        maxkey, nextmarker, child_tags, contents, namespace = parse_obs_xml_and_get_info(xml_content)
        
        if maxkey and child_tags:
            print("\n[成功] 连接和解析成功！")
            print("[*] 准备使用原始ossFileList.py的逻辑...")
            
            # 测试写入CSV
            timestamp = int(time.time())
            csv_filename = f"test_obs_{timestamp}.csv"
            
            if write_test_csv(csv_filename, contents, namespace, child_tags, url):
                print("[成功] CSV文件写入成功: " + csv_filename)
                return True
            else:
                print("[-] CSV文件写入失败")
                return False
        else:
            print("[-] 解析失败")
            return False
    else:
        print("[-] 获取数据失败")
        return False

def write_test_csv(csv_filename, contents, namespace, child_tags, base_url):
    """测试写入CSV文件"""
    try:
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csv_file:
            writer = csv.writer(csv_file)
            
            # 写入表头
            list_tags = list(child_tags)
            list_tags.append("url")
            list_tags.append("filetype")
            writer.writerow(list_tags)
            
            # 写入数据
            for content in contents:
                if namespace:
                    row = [content.findtext(f"{{{namespace}}}{tag}") for tag in child_tags]
                    key = content.findtext(f"{{{namespace}}}Key")
                else:
                    row = [content.findtext(tag) for tag in child_tags]
                    key = content.findtext("Key")
                
                url = str(base_url) + str(key)
                head, dot, file_extension = str(key).rpartition(".")
                if dot and re.match(r"^[a-zA-Z0-9]+$", file_extension):
                    pass
                else:
                    file_extension = "unknown"
                
                row.append(url)
                row.append(file_extension)
                writer.writerow(row)
        
        return True
        
    except Exception as e:
        print(f"[-] 写入CSV文件失败: {e}")
        return False

if __name__ == "__main__":
    success = test_oss_connection()
    if success:
        print("\n[成功] 测试成功！修复后的ossFileList.py应该可以正常工作")
    else:
        print("\n[失败] 测试失败，需要进一步调试")