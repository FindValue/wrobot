import sys
import os
from configparser import ConfigParser
from urllib.parse import urlparse
import time
import subprocess
import requests
import json

here = os.path.dirname(__file__)
sys.path.append(os.path.join(here, ".."))
import common

if os.path.exists("C:\Program Files (x86)\Tencent\WeChat\WeChat.exe"):
    WeChatPath = "C:\Program Files (x86)\Tencent\WeChat\\"
else:
    WeChatPath = "C:\Program Files\Tencent\WeChat\\"

# 管理员打开打开微信
# os.system(
#     r""" Powershell -Command "& { Start-Process \"%sWeChat.exe\" }" """
#     # r""" Powershell -Command "& { Start-Process \"%sWeChat.exe\" -Verb RunAs }" """
#     % WeChatPath
# )

# 获取配置参数指定机器人属于谁
# TODO 测试
# sys.argv.append("yhfz")
if len(sys.argv) == 1:
    print("未指定机器人属于信息，rss或其它")
    sys.exit(0)

dir = os.path.dirname(os.path.abspath(__file__))
# 获取运行的账号配置

# 获取端口号
# wxhelper http请求端口
url = common.cfg.get("Wxhelper", "roboturl")
presult = urlparse(url)

# 修改微信配置
fo = open(WeChatPath + "config.ini", "w")
fo.write("[config]\nport=" + str(presult.port))
fo.close()


# 获取前台微信pid
p = subprocess.check_output(
    r""" Powershell -Command "& { Get-Process | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -Property Name,Id }" """,
    stderr=subprocess.STDOUT,
    shell=True,
)
p = p.decode(errors="ignore")
p = p.replace('"', "").split("\r\n")
pid = 0
for v in p:
    arr = v.split(" ")
    l = len(arr)
    if l > 1 and arr[0] == "WeChat":
        if pid != 0:
            print("存在多个前台微信")
            exit()
        pid = arr[l - 1]

if pid == 0:
    print("没有微信前台运行")
    exit()

# 新窗口运行tcpserver
cmd = "start cmd /K python " + dir + "\\recv\\tcpserver.py " + sys.argv[1]
os.system(cmd)

# 注入打开的微信
# ConsoleInject.exe -I 18028 -p C:\Users\admin\Desktop\wxhelper-3.9.2.23-v9\tool\injector\wxhelper.dll -m 18028
cmd = "tool\\ConsoleInject.exe -I %s -p %s\\tool\\wxhelper.dll -m %s" % (pid, dir, pid)
print("注入命令", cmd, "\n")
os.system(cmd)

time.sleep(3)

# 调用接口9 hook
data = json.dumps(
    {
        "port": common.tcpport,
        "ip": "127.0.0.1",
        "url": "http://localhost:8080",
        "timeout": "3000",
        "enableHttp": "0",
    }
)
r = requests.post(url + str(9), data, headers={"Token-Source": "applets"})
r = json.loads(r.text)
print("\n", r)

# 如果有3个参数停止处理消息
if len(sys.argv) == 3:
    exit()
# 新窗口运行handle/index
cmd = "start cmd /K python " + dir + "\\handle\\index.py " + sys.argv[1]
os.system(cmd)

# 完整启动流程结束
# 
while 1:
    r = requests.post(url + str(1), data, headers={"Token-Source": "applets"})
    r = json.loads(r.text)
    if r["data"]["account"] != "":
        # 设置数据库，判断数据库是否存在对应端口
        print("账号数据", r["data"])
        break
    print("当前未登录")
    time.sleep(3)
