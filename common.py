import requests
from configparser import ConfigParser
import os
import json
import pymysql

# 获取配置
cfg = ConfigParser()
dir = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(dir, "config.ini")
cfg.read(path, encoding="UTF-8")
# 连接数据库
db = pymysql.connect(
    host=cfg.get("Database", "host"),
    user=cfg.get("Database", "user"),
    passwd=cfg.get("Database", "passwd"),
    port=int(cfg.get("Database", "port")),
    db=cfg.get("Database", "db"),
)
cursor = db.cursor()

# 接收wxhelper数据服务端口号
tcpport = cfg.getint("Recv", "port", fallback=19089)


# 调用服务器
def _post(url, data):
    r = requests.post(url, data, headers={"Token-Source": "applets"})
    return json.loads(r.text)


notiServer = cfg.get("NotiServer", "domain")


# 发送企微消息
def sendWorkwxMsg(msg):
    # TODO 域名切换
    url = notiServer + "/wrobot/notification"
    url = "https://uthrough.com/wrobot/notification"
    return _post(
        url,
        {
            "pwd": "YCFNVIB98J78EXP0WZRSJMMIKDVIMW6F8KK3TDGMRC17USX4LUC54NFTELFU5FN1",
            "msg": msg,
        },
    )
