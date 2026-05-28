# -*- coding: utf-8 -*-
# @Author  : disbb.com
# @Time    : 2024/11/18 00:27
# 修复版本：使用PowerShell获取数据，解决requests库连接问题

import csv
import time
import warnings
import re
import argparse
import requests
import xml.etree.ElementTree as ET
import pandas as pd
from pathlib import Path
import subprocess

# 忽略警告
warnings.filterwarnings("ignore")

# 用来统计所有key的列表
totoal_keys = []

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36 Edg/146.0.0.0',
    # 'Auth': 'eyJhbGciOiJIUzI1NiJ9.eyJpbnN0YW5jZUlkIjoxMzIzOTk4NzQ5MzkyMDA0MTk1LCJsb2dpbk5hbWUiOiIxMzM5NjcwODU5NSIsInRlbmFudElkIjoxMzIzOTk4NzQ5MTY5NTg1MTg1LCJpZCI6MTMzMzc1MzkwMDQ5MDIyMTU5NSwianRpIjoiZDQ3YjZkNGUtZThmOC00ZTVhLTlkYmItZjMxNDUwMmQzOWYxIiwibmJmIjoxNzYwNjY5OTgxLCJleHAiOjE3NjMyNjE5ODF9.62LOQ66qclEGp6QSqw2D-lBBXAJ4wL-TCDBRvt7n8Qw'
}

def get_obs_data_via_powershell(url):
    response = requests.get(url, verify=False, headers=headers)
    print(response.content)
    return response.content

def get_info(url):
    """获取存储桶信息"""
    xml_content = get_obs_data_via_powershell(url)
    
    if not xml_content:
        return None, None, None, None
    
    try:
        root = ET.fromstring(xml_content)
        
        # 检查命名空间
        namespace = ''
        if root.tag.startswith("{"):
            namespace = root.tag.split('}')[0].strip('{')
        
        # 获取桶信息
        maxkey = root.findtext(f".//MaxKeys")
        if namespace:
            maxkey = root.findtext(f".//{{{namespace}}}MaxKeys")
        
        nextmarker = root.findtext(f".//NextMarker")
        if namespace:
            nextmarker = root.findtext(f".//{{{namespace}}}NextMarker")
        
        # 获取所有子标签名称
        xpath_expr = ".//Contents"
        if namespace:
            xpath_expr = f".//{{{namespace}}}Contents"
        
        child_tags = set()
        for contents_element in root.findall(xpath_expr):
            for child_element in contents_element:
                if namespace:
                    child_tags.add(child_element.tag.replace(f"{{{namespace}}}", ""))
                else:
                    child_tags.add(child_element.tag)
        
        # 创建csv文件写入表头
        filename = write_csv_header(child_tags, url)
        
        return maxkey, nextmarker, filename, child_tags
        
    except ET.ParseError as e:
        print(f"[-] XML解析失败: {e}")
        return None, None, None, None
    except Exception as e:
        print(f"[-] 解析数据时发生错误: {e}")
        return None, None, None, None

def getdata(baseurl, max_keys, csv_filename, child_tags, marker='', page=0):
    """获取数据"""
    if int(max_keys) < 1000:
        max_keys = 1000
    
    url = baseurl + f'&max-keys={max_keys}&marker={marker}'
    print(f"[+] 正在获取: {url}")
    
    xml_content = get_obs_data_via_powershell(url)
    
    if not xml_content:
        return
    
    try:
        root = ET.fromstring(xml_content)
        
        # 检查命名空间
        namespace = ''
        xpath_expr = ".//Contents"
        nextmarker = None
        
        if root.tag.startswith("{"):
            namespace = root.tag.split('}')[0].strip('{')
            xpath_expr = f".//{{{namespace}}}Contents"
            nextmarker = root.findtext(f".//{{{namespace}}}NextMarker")
        
        datas = root.findall(xpath_expr)
        
        # 写入数据
        nums, is_repeate, repeate_nums, total_nums = write_csv_content(csv_filename, datas, namespace, child_tags, baseurl)
        page += 1
        print(f"[+] 第{page}页写入{nums}条数据,共计发现{total_nums}个文件")
        
        # 是否存在nextmarker存在则说明还有下一页需要迭代进行遍历，不存在则说明以及遍历完成退出
        if page >= MAX_PAGES:
            print(f"[+] 已达到最大页数限制 {MAX_PAGES}，停止继续获取")
            output_filename = split_csv_to_excel(csv_filename)
            print(f"[+] 数据分类已写入文件：{output_filename}")
            return
        
        if nextmarker is None or is_repeate == 1:
            print(f"[+] 数据结果已写入文件：{csv_filename}")
            output_filename = split_csv_to_excel(csv_filename)
            print(f"[+] 数据分类已写入文件：{output_filename}")
            return
        
        getdata(baseurl, max_keys, csv_filename, child_tags, nextmarker, page)
        
    except Exception as e:
        print(f"[-] 处理数据时发生错误：{e}")

def write_csv_header(child_tags, url):
    """写入CSV表头"""
    timestamp = int(time.time())
    url = re.sub(r"/", '', url)
    url = re.sub(r":", "_", url)
    csv_filename = f'{timestamp}.csv'
    
    with open(csv_filename, 'w', newline='', encoding='utf-8') as csv_file:
        writer = csv.writer(csv_file)
        list_tags = list(child_tags)
        list_tags.append("url")
        list_tags.append("filetype")
        writer.writerow(list_tags)
    
    return csv_filename

def write_csv_content(csv_filename, datas, namespace, child_tags, baseUrl):
    """写入CSV内容"""
    with open(csv_filename, 'a', newline='', encoding='utf-8') as csv_file:
        nums = 0
        repeate_nums = 0
        is_repeate = 0
        
        for contents_element in datas:
            if namespace:
                row = [contents_element.findtext(f"{{{namespace}}}{tag}") for tag in child_tags]
                key = contents_element.findtext(f"{{{namespace}}}Key")
            else:
                row = [contents_element.findtext(tag) for tag in child_tags]
                key = contents_element.findtext("Key")
            
            if str(key) not in totoal_keys:
                nums += 1
                totoal_keys.append(key)
                url = str(baseUrl) + str(key)
                head, dot, file_extension = str(key).rpartition(".")
                if dot and re.match(r"^[a-zA-Z0-9]+$", file_extension):
                    pass
                else:
                    file_extension = "unknown"
                row.append(url)
                row.append(file_extension)
                writer = csv.writer(csv_file)
                writer.writerow(row)
            else:
                repeate_nums += 1
        
        if repeate_nums > 2:
            is_repeate = 1
        
        return nums, is_repeate, repeate_nums, len(totoal_keys)

def split_csv_to_excel(csv_filename):
    """将CSV数据按filetype分组并保存为Excel工作表"""
    try:
        if not Path(csv_filename).is_file():
            print(f"[-] 文件 {csv_filename} 不存在")
            return
        
        df = pd.read_csv(csv_filename, encoding='gbk')
        
        if "filetype" not in df.columns:
            print(f"[-] 文件 {csv_filename} 中不存在 filetype 列")
            return
        
        output_filename = csv_filename.replace(".csv", "_Type.xlsx")
        with pd.ExcelWriter(output_filename, engine='openpyxl') as writer:
            for filetype, group in df.groupby("filetype"):
                sheet_name = re.sub(r'[\/\\\?\*\[\]\:]', '_', filetype) if filetype else "unknown"
                sheet_name = sheet_name[:31]
                group.to_excel(writer, index=False, sheet_name=sheet_name)
        
        return output_filename
    except Exception as e:
        print(f"[-] 处理CSV文件时发生错误：{e}")

def url_xml(url, baseUrl):
    """处理URL"""
    if baseUrl == '':
        baseUrl = url
    if not baseUrl.endswith('/'):
        baseUrl += ''
    
    try:
        maxkey, nextmarker, csv_filename, child_tags = get_info(url)
        if child_tags and len(child_tags) != 0:
            print("[+] 解析 XML 数据成功")
            if maxkey is None:
                maxkey = 1000
            print(f"[o] 该存储桶默认每页显示 {maxkey} 条数据")
            if nextmarker is None:
                print("[-] 该存储桶不支持 Web 翻页遍历")
            else:
                print("[+] 该存储桶支持遍历, 正在获取文件及数量")
            getdata(baseUrl, max_keys=maxkey, child_tags=child_tags, csv_filename=csv_filename)
        else:
            print("[-] 该存储桶不支持遍历, 或检查 URL 是否有误")
    except Exception as e:
        print(f"[-] 处理 URL 时发生错误：{e}")

if __name__ == '__main__':
    MAX_PAGES = 100  # 最大获取页数限制
    
    try:
        parser = argparse.ArgumentParser()
        parser.add_argument('-u', dest='oss', help='python3 ossFileList_fixed.py -u [Bucketurl]')
        parser.add_argument('-f', dest='file', help='python3 ossFileList_fixed.py -f [filename]')
        args = parser.parse_args()
        baseUrl = input("[*] 请输入存储桶根路径(不输入则和上述 URL 保持一致)：").strip()
        if not baseUrl:
            baseUrl = url.rstrip('/') + '/'
        
        if args.oss:
            url = "http://zzx-idcard-pic.obs.cn-north-1.myhuaweicloud.com/?AccessKeyId=W7RGM3ZQP2DHJIR1LFBK&Expires=1779877621&Signature=iJEYU7evIRbucxq2Xm1hM1KT/eQ="
            url_xml(url, baseUrl)
        elif args.file:
            file_path = args.file
            try:
                if not Path(file_path).is_file():
                    print(f"[-] 文件 {file_path} 不存在，请检查路径")
                else:
                    print(f"[+] 正在从文件 {file_path} 中读取 URL 列表")
                    with open(file_path, 'r', encoding='utf-8') as f:
                        for line in f:
                            url = line.strip()
                            if url:
                                print(f"[+] ----------------------------------------------------------------------\n[*] 开始解析 URL：{url}")
                                url_xml(url, baseUrl)
                                totoal_keys = []  # 统计清零
            except Exception as e:
                print(f"[-] 无法读取文件：{e}")
    except KeyboardInterrupt:
        print("Bye~ disbb.com")