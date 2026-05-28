import dns.resolver
domain="cwxt.nbgh.gov.cn"
cname=dns.resolver.query(domain,'CNAME')  #指定查询类型为CNAME
for i in cname.response.answer: #结果将回应cname后的目标域名
    for j in i.items:
        print (j.to_text())