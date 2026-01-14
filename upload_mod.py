'''
原版：从登录接口获取一个token（并没有接口能返回token，就当是return一个假的token）
用上传文件的函数携带这个token上传指定文件
'''
# import requests, json
# # 函数：登录，获取token
# def login(username, password):
#     ret = requests.post(upload_url, json = {'username':username,'password':password})
#     obj = json.loads(ret.content.decode('utf8'))
#     print(obj)
#     print('-----')
#     # 假设登录成功后返回了一个假token来模拟
#     tokenID = 'aaabbbcccdddeeefff'
#     return tokenID

# # 函数：上传文件
# def upload_file(file_path, upload_url, tokenID):
#     headers = {'Authorization': f'Bearer {tokenID}'}
#     # 读取本地 .zip 文件（如 d:\FlyingCar.zip）
#     with open(file_path, 'rb') as f:
#         files = {'file':f}
#         response = requests.post(upload_url, files=files, headers=headers)
#         print(response.json())
#         # 打印并判断状态码
#         print(response.status_code)
#         if response.status_code != 200:
#             print('服务器返回错误！')
#             return False
#         # 解析json然后对是否上传成功进行判断
#         obj = response.json()
#         if 'files' in obj and 'file' in obj['files']:
#             print('已检查到files["file"]字段，文件已经上传成功！')
#             return True
#         else:
#             print('未检查到指定的file字段，文件上传失败')
#             return False
# file_path = 'FlyingCar.zip'
# upload_url = 'http://httpbin.org/post'
# tokenID = login('byhy', '88888888')
# ret = upload_file(file_path, upload_url, tokenID)

'''
改进后：利用apifoxmock了两个测试接口（login和upload），
先登录拿token后携带token上传文件，
参数化设计可以指定任意文件，
'''
import requests, json
import argparse
import os
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 参数化
def parse_args():
    parser = argparse.ArgumentParser(description="MC Mod 自动上传工具")
    parser.add_argument("--file", required=True, help="要上传的 .zip 文件路径")
    parser.add_argument("--url", default=upload_url, help="上传接口地址")
    return parser.parse_args()
# 函数：登录，获取token
def login(username, password, login_url):
    ret = requests.post(login_url, json = {'username':username,'password':password}, verify=False)
    if ret.status_code != 200:
        print(f'登录失败，状态码为：{ret.status_code}')
        return False
    token = ret.json()['data']['access_token']
    print("✅ 登录成功！")
    print('-----')
    return token

# 封装断言函数
def assert_upload_success(response):
    if response.status_code != 200:
        print(f"HTTP 状态码异常: {response.status_code}")
        return False
    try:
        data = response.json()
        # 适配 httpbin 的响应结构
        if data['code'] != 200 or data['msg'] != 'Mod uploaded successfully':
            print("返回字段的结果错误")
            return False
    except ValueError:
        print("响应不是有效的 JSON")
        return False
    
    print("✅ 上传成功验证通过")
    return True

# 函数：上传文件
def upload_file(file_path, tokenID, upload_url):
    headers = {'Authorization': f'Bearer {tokenID}'}
    # 判断文件是否存在
    if not os.path.isfile(file_path):
        print(f'文件不存在：{file_path}')
        return False
    # 读取本地 .zip 文件（如 d:\FlyingCar.zip）
    with open(file_path, 'rb') as f:
        files = {'file':f}
        response = requests.post(upload_url, files=files, headers=headers)
    if not assert_upload_success(response):
        print("💥 上传验证失败，脚本终止")
        return False
    return True

login_url = 'http://127.0.0.1:4523/m1/3429437-1298560-default/api/login/'
upload_url = 'http://127.0.0.1:4523/m1/3429437-1298560-default/api/upload'
token = login('byhy', '88888888', login_url)
args = parse_args()
print(f"📤 正在上传: {args.file} 到 {args.url}")
success = upload_file(args.file, token, args.url)
if success:
    print("🎉 上传完成！")
else:
    print("⚠️ 上传失败，请检查日志")
