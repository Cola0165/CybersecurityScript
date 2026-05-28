import ipaddress
import threading
import re
#引入正则表达式模块
import os
import sys
#性能卡爆版
 
def cal_ip(ip_net):
    try:
        print(ip_net)
        net = ipaddress.ip_network(ip_net, strict=False)
        # print('IP版本号： ' + str(net.version))
        # print('是否是私有地址： ' + str(net.is_private))
        # print('IP地址总数: ' + str(net.num_addresses))
        # print('可用IP地址总数： ' + str(len([x for x in net.hosts()])))
        # print('网络号： ' + str(net.network_address))
        # print('起始可用IP地址： ' + str([x for x in net.hosts()][0]))
        # print('最后可用IP地址： ' + str([x for x in net.hosts()][-1]))
        # print('可用IP地址范围： ' + str([x for x in net.hosts()][0]) + '-' + str([x for x in net.hosts()][-1]))
        # print('掩码地址： ' + str(net.netmask))
        # print('反掩码地址： ' + str(net.hostmask))
        # print('广播地址： ' + str(net.broadcast_address))
        LineIP = str([x for x in net.hosts()][0]) + '-' + str([x for x in net.hosts()][-1])
        line_IP.append(str(net.network_address) + '-' + str(net.broadcast_address) + '\n')
        #ip_net = ""
        #return ip_net
    except ValueError:
        print('您输入格式有误，请检查！')
 
if __name__ == '__main__':
    line_IP = []
    #读取文件获取IP与掩码
    lines = open('ip_mask.txt','r').readlines() #打开文件，读入每一行
    #print(lines)
    
    #ip_net = '192.168.1.1/24'
    #thread = threading.Thread(target=cal_ip)
    #thread.start()
    #thread.join()
    for s in lines:
        s = s.strip()
        cal_ip(s)
    with open("ip_mask_2.txt", mode='w', encoding='utf-8') as fp:
        for f in line_IP:
            fp.write(f) # write是写入
        #fp.close() # 关闭文件
    print("写入完成")
 
        
            
        