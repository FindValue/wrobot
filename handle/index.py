import json
import threading
import xml.dom.minidom
import datetime
import time
import random
import os
import sys
import os
import re

from pywechat.pywechat.Errors import NoSuchFriendError
from pywechat.pywechat.WechatAuto import Files

here = os.path.dirname(__file__)
sys.path.append(os.path.join(here, ".."))
import common


ower = common.cfg.get("Wxhelper", "uid")
# 忽略id
ignoreIds = []
keys = common.cfg.items("IgnoreIds")
for k, v in keys:
    ignoreIds.append(k)

# 欢迎语、错误暗号回复、图片发送路径
welcome = common.cfg.get("Message", "welcome")
welcome = welcome.replace("\\n", "\n")
unknown = common.cfg.get("Message", "unknown")
unknown = unknown.replace("\\n", "\n")
robot_url = common.cfg.get("Wxhelper", "roboturl")
rotot_name = common.cfg.get("Recv", "name")

IMG_DIR = common.commoncfg.get("Image", "dir")
notiserver = common.serverdomain + "serviceapi/client/v1/"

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
    url = notiserver + "qrcode/show"
    r = common._post(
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
    return common._post(url, json.dumps(data))


# 发送文本信息
def textMsg(wxid, msg, id):
    if msg == "":
        return

    now = time.time()
    local_time = time.localtime(now)
    formatted_time = (
        "\n\n" + time.strftime("%S", local_time) + f".{int(now % 1 * 1000):03d}"
    )
    res = post_request(2, {"wxid": wxid, "msg": msg + formatted_time})
    if res["code"] == 0:
        # 0失败 其它成功
        common.sendWorkwxMsg("发送文本信息失败:%d" % id)
    # 发送成功睡眠
    ssec = random.randint(1200, 2000) / 1000
    time.sleep(ssec)


# 发送公号信息
def publicMsg(content, wxid, id):
    obj = json.loads(content)
    res = post_request(
        62,
        {
            "appname": obj["nickname"],
            "username": obj["user_name"],
            "title": obj["msg_title"],
            "url": obj["msg_link"],
            "thumburl": obj["msg_cdn_url"],
            "digest": obj["msg_desc"],
            "wxid": wxid,
        },
    )
    if res["code"] != 0:
        common.sendWorkwxMsg("发送公号失败:%d" % id)


# 小程序
def appletMsg(appid, wxid, id):
    res = post_request(64, {"appletId": appid, "wxid": wxid})
    if res["code"] == 0:
        pass


# 完成消息处理
def finishProcess(wxid, id):
    common.cursor.execute(
        "update wrobot set process=1, wxid=%s where id=%s",
        (wxid, id),
    )


def groupInfo(obj, id):
    common.cursor.execute(
        "select * from wx_group where gid=%s and port=%s",
        (obj["fromGroup"], common.tcpport),
    )
    data = common.cursor.fetchone()
    if data == None and "@" in obj["fromGroup"]:
        # 获取群名
        res = post_request(55, {"id": obj["fromGroup"]})
        if res["code"] == 1:
            url = notiserver + "wechatgroup/id/update"
            r = common._post(
                url,
                {
                    "openid": "true",
                    "name": res["name"],
                    "id": obj["fromGroup"],
                    "agent_uid": ower,
                },
            )
            if r["code"] != 0:
                common.sendWorkwxMsg("群设置错误 %s %s" % (res["name"], r["msg"]))
            else:
                common.cursor.execute(
                    "insert into wx_group(gid, port, name) values(%s, %s, %s)",
                    (obj["fromGroup"], common.tcpport, res["name"]),
                )
    # 消息处理完毕
    finishProcess(obj["fromUser"], id)


# 邀请进群
def inviteGroup(obj, id, wxid, msg):
    res = parseGroupInfo(obj["content"])
    if res["code"] == 0:
        ginfo = {"gid": res["data"]}
        if type(ginfo["gid"]) != str:
            common.sendWorkwxMsg("%d 未找到群：%s" % (id, obj["content"]))
            finishProcess(obj["fromUser"], id)
            return 0
        # 先查询群是否存在
        res = post_request(55, {"id": ginfo["gid"]})
        if res["name"] == "":
            common.sendWorkwxMsg("%d 未查询到群：%s" % (id, obj["content"]))
            finishProcess(obj["fromUser"], id)
            return 0
        time.sleep(random.randint(1200, 2800) / 1000)
        # 获取群人数
        res = post_request(25, {"chatRoomId": ginfo["gid"]})
        if res["code"] == 1:
            ids = res["data"]["members"].split("^G")
            # 判断是否在群里面
            if wxid not in ids:
                length = len(ids)
                if length > 450 and length % 10 == 0:
                    common.sendWorkwxMsg("当前群人数 %d %s" % (length, ginfo["gid"]))
                common.cursor.execute(
                    "update wx_group set number=%s where gid=%s",
                    (length, ginfo["gid"]),
                )
                if length == 500:
                    common.sendWorkwxMsg("该群满500:%s" % ginfo["gid"])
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
                    common.sendWorkwxMsg("邀请进群失败:%d" % id)
                else:
                    if length < 40:
                        time.sleep(random.randint(2200, 3500) / 1000)
                        textMsg(wxid, "已邀请您进入%s" % obj["content"], id)
                    # 晚些时间检测是否邀请成功
                    # cursor.execute(
                    #     "insert into wrobot(type, content, wxid, process) values(49, %s, %s, 0)"
                    #     % (json.dumps({"wxid": wxid}), wxid)
                    # )
                    pass
            else:
                textMsg(wxid, "您已在%s" % obj["content"], id)
    else:
        if wxid not in ignoreIds:
            textMsg(wxid, msg, id)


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
            # textMsg(wxid, "pong", id)
            finishProcess(wxid, id)
            return 1
        if "谢" in obj["content"] and wxid not in ignoreIds:
            # textMsg(wxid, "客气啦~", id)
            finishProcess(wxid, id)
            return 1
        # 判断是否打招呼内容
        hello = '"content":"以上是打招呼的内容","fromGroup":"' + obj["fromGroup"] + '"'
        common.cursor.execute(
            "select * from wrobot where content LIKE CONCAT('%%', %s, '%%') AND id>%s AND type=10000 AND port=%s",
            (hello, id, common.tcpport),
        )
        data = common.cursor.fetchone()
        if data != None:
            finishProcess(obj["fromUser"], id)
            return 0
        # 对content字段解析，邀请进群
        # inviteGroup(obj, id, wxid, unknown)
        common.sendWorkwxMsg("微信%s 收到消息：%s" % (rotot_name, obj["content"]))

        finishProcess(wxid, id)
        return 1


# 是否已添加
def alreadyAdd(wxid):
    common.cursor.execute(
        "select * from wrobot where wxid=%s and type=37 and process=1 and port=%s",
        (wxid, common.tcpport),
    )

    data = common.cursor.fetchone()
    return data


# 添加好友
def addFriend(obj, id):
    dom = xml.dom.minidom.parseString(obj["content"])
    root = dom.documentElement
    wxid = root.getAttribute("fromusername")
    # TODO 判断所有号是否已添加用户

    common.sendWorkwxMsg("微信%s 收到好友请求" % rotot_name)
    finishProcess(wxid, id)
    return
    # 通过名片分享
    scene = root.getAttribute("scene")
    if scene == "17":
        nickname = root.getAttribute("fromnickname")
        common.sendWorkwxMsg("名片分享好友:%d %s" % (id, nickname))
        finishProcess(wxid, id)
        return

    data = alreadyAdd(wxid)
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
            common.sendWorkwxMsg("添加好友失败:%d" % id)
            process = 2  # 添加好友失败
        common.cursor.execute(
            "update wrobot set process=%s, wxid=%s where id=%s",
            (process, wxid, id),
        )
        if process == 2:
            return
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


# 发送图片
def sendPic(obj, id):
    # 图片名称
    picpath = IMG_DIR + obj["content"]

    try:
        Files.send_file_to_friend(
            friend=obj["uname"],
            file_path=picpath,
            is_maximize=False,
        )
        time.sleep(random.randint(1300, 2000) / 1000)
        # 还有相同未处理内容不删除
        piconpeat = '"content":"' + obj["content"] + '"'
        common.cursor.execute(
            "select * from wrobot where content LIKE CONCAT('%%', %s, '%%') AND id>%s AND process=0 AND type=-3",
            (piconpeat, id),
        )
        data = common.cursor.fetchone()
        if data == None:
            os.remove(picpath)
    except NoSuchFriendError as e:
        common.sendWorkwxMsg("发送图片失败:%d" % id)

    finishProcess(obj["toUser"], id)


def processingMsg():
    ssec = 0  # 睡眠时间
    # 用于判断消息是否重复处理
    pre_id = -1
    while 1:
        # 从数据库读取信息判断
        common.cursor.execute(
            "select * from wrobot where process=0 and port=%s limit 1", (common.tcpport)
        )
        data = common.cursor.fetchone()
        if data != None:
            if pre_id == data[0]:
                common.sendWorkwxMsg("重复处理消息 %d" % pre_id)
                break
            pre_id = data[0]
            # 微信消息时间
            obj = json.loads(data[3])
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
                    # 主动添加好友处理
                    customadd = re.search(
                        "你已添加了(.*?)，现在可以开始聊天了。", obj["content"]
                    )
                    if customadd:
                        dataadd = alreadyAdd(obj["fromUser"])
                        if dataadd == None:
                            textMsg(obj["fromUser"], welcome, data[0])
                        finishProcess(obj["fromUser"], data[0])
                    else:
                        groupInfo(obj, data[0])
                elif obj["type"] == 1:
                    if recvMsg(obj, data[0]) == 1:  # 私聊消息
                        ssec = random.randint(3000, 10000) / 1000
                    else:  # 群消息
                        ssec = random.randint(1300, 2300) / 1000
                elif obj["type"] == -3:  # 发送图片
                    sendPic(obj, data[0])
                    ssec = random.randint(2000, 3000) / 1000
                elif obj["type"] == -4:  # 发送文本
                    textMsg(obj["toUser"], obj["content"], data[0])
                    finishProcess(obj["toUser"], data[0])
                elif obj["type"] == -5:  # 发送公众号
                    publicMsg(obj["content"], obj["toUser"], data[0])
                    finishProcess(obj["toUser"], data[0])
                    pass
                else:
                    # 其它信息暂不处理
                    common.cursor.execute(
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
        common.db.ping(reconnect=True)


if __name__ == "__main__":
    p_msg = threading.Thread(target=processingMsg)
    p_msg.start()

print("主线程结束")
