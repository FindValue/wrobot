import requests
from configparser import ConfigParser
import os
import json
import pymysql
import sys

# 获取配置
# 获取配置参数指定机器人属于谁
if len(sys.argv) == 1:
    print("未指定机器人属于信息，rss或其它")
    sys.exit(0)

dir = os.path.dirname(os.path.abspath(__file__))
# 通用配置
path = os.path.join(dir, "config/common.ini")
commoncfg = ConfigParser()
commoncfg.read(path, encoding="UTF-8")
# 连接数据库
db = pymysql.connect(
    host=commoncfg.get("Database", "host"),
    user=commoncfg.get("Database", "user"),
    passwd=commoncfg.get("Database", "passwd"),
    port=int(commoncfg.get("Database", "port")),
    db=commoncfg.get("Database", "db"),
)
cursor = db.cursor()

serverdomain = commoncfg.get("Server", "domain")

cfg = ConfigParser()
path = os.path.join(dir, "config/config." + sys.argv[1] + ".ini")
cfg.read(path, encoding="UTF-8")
# 接收wxhelper数据服务端口号
tcpport = cfg.getint("Recv", "port", fallback=19089)


# 调用服务器
def _post(url, data):
    r = requests.post(url, data, headers={"Token-Source": "applets"})
    return json.loads(r.text)


# 发送企微消息
def sendWorkwxMsg(msg):
    url = serverdomain + "/wrobot/notification"
    return _post(
        url,
        {
            "pwd": "YCFNVIB98J78EXP0WZRSJMMIKDVIMW6F8KK3TDGMRC17USX4LUC54NFTELFU5FN1",
            "msg": msg,
        },
    )
