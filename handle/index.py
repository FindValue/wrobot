import json
import threading
import xml.dom.minidom
import datetime
import time
import random
import pymysql
import requests
import os
from configparser import ConfigParser


# 读取配置文件
cfg = ConfigParser()
dir = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(dir, "robot.ini")
cfg.read(path, encoding="UTF-8")

welcome = cfg.get("Message", "welcome")
welcome = welcome.replace("\\n", "\n")
unknown = cfg.get("Message", "unknown")
unknown = unknown.replace("\\n", "\n")
IMG_DIR = cfg.get("Image", "dir")
domain = cfg.get("Server", "domain")
robot_url = cfg.get("Server", "robot_url")
# 数据库操作
db = pymysql.connect(
    host=cfg.get("Database", "host"),
    user=cfg.get("Database", "user"),
    passwd=cfg.get("Database", "passwd"),
    port=int(cfg.get("Database", "port")),
    db=cfg.get("Database", "db"),
)
cursor = db.cursor()


def _post(url, data):
    r = requests.post(url, data, headers={"Token-Source": "applets"})
    return json.loads(r.text)


# 发送企微消息
def sendWorkwxMsg(msg):
    # TODO 域名切换
    url = domain + "/wrobot/notification"
    url = "https://uthrough.com/wrobot/notification"
    return _post(
        url,
        {
            "pwd": "YCFNVIB98J78EXP0WZRSJMMIKDVIMW6F8KK3TDGMRC17USX4LUC54NFTELFU5FN1",
            "msg": msg,
        },
    )


# 山西
# data = [
#     {"id": "20613863293@chatroom", "name": "阳羡山湖音乐节"},
# ]

# for i, men in enumerate(data):
#     url = domain + "wechatgroup/id/update"
#     r = _post(
#         url,
#         {
#             "openid": "true",
#             "name": men["name"],
#             "id": men["id"],
#         },
#     )
#     if r["code"] != 0:
#         sendWorkwxMsg("群设置错误 %s %s" % (men["name"], r["msg"]))
#     pass


# 解析进群指令
def parseGroupInfo(pwd):
    pwd = pwd.strip()
    url = domain + "qrcode/show"
    r = _post(
        url,
        {
            "openid": "true",
            "password": pwd,
        },
    )
    return r


robot_api = {
    23: "添加好友",
    2: "发送文本信息",
    5: "发送图片",
    55: "查询群名",
    25: "获取群人数",
    28: "邀请入群",  # 不到40人
    59: "邀请入群",  # 满40人
    62: "发送公众号",
}


# 调用注入接口
def post_request(number, data):
    url = robot_url + str(number)
    if number in robot_api:
        print(datetime.datetime.now(), "调用机器人", robot_api[number])
    else:
        print(datetime.datetime.now(), "调用未记录api", number)
    return _post(url, json.dumps(data))


# 发送文本信息
def textMsg(wxid, msg, id):
    res = post_request(2, {"wxid": wxid, "msg": msg})
    if res["code"] == 0:
        # 0失败 其它成功
        sendWorkwxMsg("发送文本信息失败:%d" % id)
    # 发送成功睡眠
    ssec = random.randint(1200, 2000) / 1000
    time.sleep(ssec)


# 发送公号信息
def publicMsg(url, wxid, id):
    res = post_request(
        62,
        {
            "appname": "电手",
            "username": "gh_271633b4f577",
            "title": "PC硬件、数码产品彻底反转，搞机佬春天回来了",
            "url": "http://mp.weixin.qq.com/s?__biz=Mzg3MzY2MjgxMg==&mid=2247712540&idx=1&sn=bd8e8b0d9f2753f3c34a2bfc01770510&chksm=ced16f2ff9a6e639cc9bb76631ff03487f86486f0f29fcf9f8bed754354cb20eda31cc894a56&scene=0&xtrack=1#rd",
            "thumburl": "https://mmbiz.qpic.cn/sz_mmbiz_jpg/tpzwaqMCicQyEkBtLgibrKXVKD5gGUEtL00rJ2pxmpmmP9KgoBHiciamYhqZ0ff4kNlnPpnATqozxgRq4AtEzibo4iaw/640?wxtype=jpeg&wxfrom=0",
            "digest": "这谁顶得住？",
            "wxid": wxid,
        },
    )
    if res["code"] != 0:
        sendWorkwxMsg("发送公号失败:%d" % id)


# 小程序
def appletMsg(appid, wxid, id):
    res = post_request(64, {"appletId": appid, "wxid": wxid})
    if res["code"] == 0:
        pass


# 完成消息处理
def finishProcess(wxid, id):
    cursor.execute(
        "update wrobot set process=1, wxid=%s where id=%s",
        (wxid, id),
    )


def groupInfo(obj, id):
    cursor.execute("select * from wx_group where gid=%s", (obj["fromGroup"]))
    data = cursor.fetchone()
    if data == None and "@" in obj["fromGroup"]:
        # 获取群名
        res = post_request(55, {"id": obj["fromGroup"]})
        if res["code"] == 1:
            url = domain + "wechatgroup/id/update"
            r = _post(
                url,
                {
                    "openid": "true",
                    "name": res["name"],
                    "id": obj["fromGroup"],
                },
            )
            if r["code"] != 0:
                sendWorkwxMsg("群设置错误 %s %s" % (res["name"], r["msg"]))
                pass
            cursor.execute(
                "insert into wx_group(gid, name) values(%s, %s)",
                (obj["fromGroup"], res["name"]),
            )
    # 消息处理完毕
    finishProcess(obj["fromUser"], id)


# 邀请进群
def inviteGroup(obj, id, wxid, msg):
    res = parseGroupInfo(obj["content"])
    if res["code"] == 0:
        ginfo = {"gid": res["data"]}
        if type(ginfo["gid"]) != str:
            sendWorkwxMsg("%d 未找到群：%s" % (id, obj["content"]))
            finishProcess(obj["fromUser"], id)
            return 0
        # 获取群人数
        res = post_request(25, {"chatRoomId": ginfo["gid"]})
        if res["code"] == 1:
            ids = res["data"]["members"].split("^G")
            # 判断是否在群里面
            if wxid not in ids:
                length = len(ids)
                if length > 450 and length % 10 == 0:
                    sendWorkwxMsg("当前群人数 %d %s" % (length, ginfo["gid"]))
                cursor.execute(
                    "update wx_group set number=%s where gid=%s",
                    (length, ginfo["gid"]),
                )
                if length == 500:
                    sendWorkwxMsg("该群满500:%s" % ginfo["gid"])
                    ssec = random.randint(500, 2000) / 1000
                    time.sleep(ssec)
                    return 0
                time.sleep(random.randint(1200, 3000) / 1000)
                data = {"chatRoomId": ginfo["gid"], "memberIds": wxid}
                if length >= 40:
                    res = post_request(59, data)
                else:
                    res = post_request(28, data)
                # res = post_request(59 if length >= 40 else 28, data)
                if res["code"] != 1:
                    sendWorkwxMsg("邀请进群失败:%d" % id)
                else:
                    if length < 40:
                        time.sleep(random.randint(2200, 3500) / 1000)
                        textMsg(wxid, "已邀请您进群", id)
                    # 晚些时间检测是否邀请成功
                    # cursor.execute(
                    #     "insert into wrobot(type, content, wxid, process) values(49, %s, %s, 0)"
                    #     % (json.dumps({"wxid": wxid}), wxid)
                    # )
                    pass
            else:
                textMsg(wxid, "您已在该群", id)
    else:
        textMsg(wxid, msg, id)


ignoreIds = [
    "yihuoxu",
    "wxid_psxtxzt8ha8e21",  # 志愿者
    "wxid_hn4evt9pmul222",  # 动物园
    "wxid_2z4wuy84lzho22",  # Fs18404794442
    "wxid_atm6d8bwh88e22",  # lsj030102
    "wxid_qhzmor95yygc22",  # 投递信息志愿者
]


# 收到消息
def recvMsg(obj, id):
    # 当前群消息不处理
    if "@" in obj["fromGroup"]:
        # 推送群到远程数据库，先修改群名
        groupInfo(obj, id)
        return 0
    else:
        wxid = obj["fromUser"]
        if "ping" in obj["content"]:
            textMsg(wxid, "pong", id)
            finishProcess(wxid, id)
            return 1
        if wxid in ignoreIds:  # 志愿者
            finishProcess(wxid, id)
            return 1
        if "谢" in obj["content"]:
            textMsg(wxid, "客气啦~", id)
            finishProcess(wxid, id)
            return 1
        # 判断是否打招呼内容
        hello = '"content":"以上是打招呼的内容","fromGroup":"' + obj["fromGroup"] + '"'
        cursor.execute(
            "select * from wrobot where content LIKE CONCAT('%%', %s, '%%') AND id>%s AND type=10000",
            (hello, id),
        )
        data = cursor.fetchone()
        if data != None:
            finishProcess(obj["fromUser"], id)
            return 0
        # 对content字段解析，邀请进群
        inviteGroup(obj, id, wxid, unknown)

        finishProcess(wxid, id)
        return 1


# 添加好友
def addFriend(obj, id):
    dom = xml.dom.minidom.parseString(obj["content"])
    root = dom.documentElement
    wxid = root.getAttribute("fromusername")
    # TODO 判断所有号是否已添加用户
    # 判断是否已添加
    cursor.execute(
        "select * from wrobot where wxid=%s and type=37 and process=1", (wxid)
    )

    data = cursor.fetchone()
    if data != None:
        # 已添加好友
        finishProcess(wxid, id)
    else:
        v3 = root.getAttribute("encryptusername")
        v4 = root.getAttribute("ticket")
        res = post_request(23, {"v3": v3, "v4": v4, "permission": 0})
        # 处理情况
        process = 0
        if res["code"] == 1:
            process = 1
        else:
            sendWorkwxMsg("添加好友失败:%d" % id)
            process = 2  # 添加好友失败
        cursor.execute(
            "update wrobot set process=%s, wxid=%s where id=%s",
            (process, wxid, id),
        )
        # 判断进群/发送欢迎语
        time.sleep(random.randint(2200, 3500) / 1000)
        obj = {
            "content": root.getAttribute("content"),
            "fromUser": wxid,
        }
        inviteGroup(obj, id, wxid, welcome)


# 异常消息
def unprocessMsg(obj):
    pass


# 去php接口下载微博图片
def download_pic():
    r = requests.get(
        "https://wx1.sinaimg.cn/large/dc0f090bly1hnym51cllyj20u01ux4k3.jpg"
    )
    with open("C:/Users/E/Desktop/wbpic.jpg", "wb") as file_obj:
        file_obj.write(r.content)


# 发送图片
def sendPic(obj, id):
    # 图片名称
    res = post_request(
        5,
        {
            "wxid": obj["gid"],
            "imagePath": IMG_DIR + obj["name"],
        },
    )
    if res["code"] == 0:
        sendWorkwxMsg("发送图片失败:%d" % id)
    finishProcess(obj["gid"], id)


def processingMsg():
    ssec = 0  # 睡眠时间
    # 用于判断消息是否重复处理
    pre_id = -1
    while 1:
        # 从数据库读取信息判断
        cursor.execute("select * from wrobot where process=0 limit 1")
        data = cursor.fetchone()
        if data != None:
            if pre_id == data[0]:
                sendWorkwxMsg("重复处理消息 %d" % pre_id)
                break
            pre_id = data[0]
            # 微信消息时间
            obj = json.loads(data[2])
            tarr = time.strptime(obj["time"], "%Y-%m-%d %H:%M:%S")
            ctime = time.mktime(tarr)
            now = datetime.datetime.now()
            ssec = ssec if ssec > 3 else random.randint(3000, 10000) / 1000
            if now.timestamp() - ctime > ssec:
                # print(now, data, "\n")
                if obj["type"] == 37:
                    addFriend(obj, data[0])
                    ssec = random.randint(3000, 10000) / 1000
                elif obj["type"] == 10000:
                    groupInfo(obj, data[0])
                elif obj["type"] == 1:
                    if recvMsg(obj, data[0]) == 1:  # 私聊消息
                        ssec = random.randint(3000, 10000) / 1000
                    else:  # 群消息
                        ssec = random.randint(1300, 2300) / 1000
                elif obj["type"] == -3:  # 发送图片
                    sendPic(obj, data[0])
                    ssec = random.randint(2000, 3000) / 1000
                else:
                    # 其它信息暂不处理
                    cursor.execute(
                        "update wrobot set process=1 where id=%s",
                        (data[0]),
                    )
                    # 此处可以快速处理
                    ssec = 0.1
            else:
                pre_id -= 1
                print("收到信息与当前间隔时间过短", now, data, ssec, "\n")
        else:
            ssec = random.randint(3000, 10000) / 1000
            print(datetime.datetime.now(), "无待处理数据.", "\n")

        # 睡眠时间 3~5
        time.sleep(ssec)
        db.ping(reconnect=True)


if __name__ == "__main__":
    p_msg = threading.Thread(target=processingMsg)
    p_msg.start()

print("主线程结束")
