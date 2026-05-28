import requests
import base64

sum=0
for _ in range(30):
    # 获取图片验证码
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json; charset=UTF-8',
        'DNT': '1',
        'Origin': 'https://xsqy.cnpsec.com',
        'Referer': 'https://xsqy.cnpsec.com/wt/',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 MicroMessenger/7.0.20.1781(0x6700143B) NetType/WIFI MiniProgramEnv/Windows WindowsWechat/WMPF WindowsWechat(0x6309092b)XWEB/14185',
        'sec-ch-ua': '""',
        'sec-ch-ua-mobile': '?1',
        'sec-ch-ua-platform': '""',
        'withCredentials': 'true',
    }

    params = {
        'd': '1752476997753',
        '_mdc_device_id': 'H-h6Wul238SA',
        '_mdc_trace_id': 'tPs6ex',
        'timestamp': '1752476997330',
    }

    json_data = {
        'timestamp': 1752476997330,
        '_mdc_device_id': 'H-h6Wul238SA',
    }

    response = requests.post(
        'https://xsqy.cnpsec.com/api/wt/front/api/authless/check/imageCode/getImageCode.img',
        params=params,
        headers=headers,
        json=json_data,
    )

    image_data = response.content  
    base64_encoded = base64.b64encode(image_data).decode('utf-8')  # 解码为字符串 

    # 识别图片验证码
    headers = {
        'accept': 'application/json',
        'Content-Type': 'application/json',
    }

    json_data = {
        'ImageBase64': base64_encoded,
    }

    response = requests.post('http://127.0.0.1:6688/identify_GeneralCAPTCHA', headers=headers, json=json_data)

    # 请求短信发送接口

    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json; charset=UTF-8',
        'DNT': '1',
        'Origin': 'https://xsqy.cnpsec.com',
        'Referer': 'https://xsqy.cnpsec.com/wt/',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 MicroMessenger/7.0.20.1781(0x6700143B) NetType/WIFI MiniProgramEnv/Windows WindowsWechat/WMPF WindowsWechat(0x6309092b)XWEB/14185',
        'sec-ch-ua': '""',
        'sec-ch-ua-mobile': '?1',
        'sec-ch-ua-platform': '""',
        'withCredentials': 'true',
    }

    params = {
        '_mdc_device_id': 'H-h6Wul238SA',
        '_mdc_trace_id': 'dRIVJz',
        'timestamp': '1752478171886',
    }

    json_data = {
        'timestamp': 1752478171886,
        '_mdc_device_id': 'H-h6Wul238SA',
        'busin_component_id': '474b3611e56caaacae3bccfa21545b0b',
        'busin_type': '600474',
        'request_no': 'temp-6ef4fef1-d30f-49ce-b412-eadf88bc61f9',
        'input_mobile_tel': '手机号码',
        'need_verify_img_code': '1',
        'check_auth_type': '0',
        'verify_img_code': response.json()['result'],
    }

    response = requests.post(
        'https://xsqy.cnpsec.com/api/wt/front/api/authless/page/flow/cpefront/verify-mobile-no-login/sendSmsAuthCode',
        params=params,
        headers=headers,
        json=json_data,
    )

    if response.json()['error']['error_no']=='0':
        sum+=1
print(sum)