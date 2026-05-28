s=input()
a=str(input())
b=True
count=0
for i in s:
    count =count+1
    if i==a:
        print("index=%d"%count)
        b=False
        break
if b==True:
    print("can't find letter %s"%a)