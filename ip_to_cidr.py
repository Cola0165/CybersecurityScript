#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IP Range to CIDR Converter
将 IP 范围转换为 CIDR 格式
"""

import ipaddress

def range_to_cidrs(start_ip_str, end_ip_str):
    """将 IP 范围转换为 CIDR 列表（使用最优合并）"""
    start = ipaddress.ip_address(start_ip_str)
    end = ipaddress.ip_address(end_ip_str)
    
    # 使用 collapse_addresses 来合并
    networks = list(ipaddress.summarize_address_range(start, end))
    
    # 进一步优化合并相邻的 CIDR
    if not networks:
        return []
    
    # 按起始地址排序
    networks.sort()
    
    # 尝试合并可以合并的网络
    collapsed = list(ipaddress.collapse_addresses(networks))
    
    return [str(net) for net in collapsed]

def main():
    input_file = 'ip.txt'
    output_file = 'ip_cidr.txt'
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    results = []
    total_input = len(lines)
    
    for line in lines:
        line = line.strip()
        if not line or '-' not in line:
            continue
        
        try:
            start_ip, end_ip = line.split('-')
            start_ip = start_ip.strip()
            end_ip = end_ip.strip()
            
            cidrs = range_to_cidrs(start_ip, end_ip)
            results.extend(cidrs)
        except Exception as e:
            print(f"处理行 '{line}' 时出错: {e}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for cidr in results:
            f.write(cidr + '\n')
    
    print(f"转换完成!")
    print(f"输入: {total_input} 条 IP 范围")
    print(f"输出: {len(results)} 个 CIDR 网段")
    print(f"结果已保存到: {output_file}")

if __name__ == '__main__':
    main()
