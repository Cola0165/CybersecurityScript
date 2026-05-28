# import requests
import pymysql
import ipaddress

o = []
host = '127.0.0.1'
port = 3306
db = 'jhtelecom'
user = 'root'
password = '123456'

def get_connection():
    conn = pymysql.connect(host=host, port=port, db=db, user=user, password=password)
    return conn
conn = get_connection()
file = open("outdanwei.txt", "a",encoding="utf-8")
with open("ip.txt", "r", encoding="utf-8") as fp:
    for i in fp.readlines():
        if i != '\n':
            ip = ipaddress.IPv4Address(i.strip())
            # conn = get_connection()
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            cursor.execute("select * from dy where "+ str(int(ip)) +" between ip_start_num and ip_end_num " )
            data = cursor.fetchone()
            cursor.close()
            # conn.close()
            if  data == None:
                file.writelines('\n')
                continue
            file.writelines(data['address']+'\n')
            # o.append(data['location']+'\n')
            # url = 'http://127.0.0.1:20005/isp?ip=' + str(i.replace("\n",""))
            # response = requests.get(url)
            # response.encoding = 'utf-8'
            # o.append(response.text+'\n')
        else:
            file.writelines('\n')
            # o.append('\n')
file.close()
# with open("out.txt", "w") as fp:
#     fp.writelines(o)
# with open("outisp.txt", "w", encoding="utf-8") as fp:
#     fp.writelines(o)
conn.close()