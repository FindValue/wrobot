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
from pywechat.pywechat.WechatAuto import Files, FriendSettings, GroupSettings, Messages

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
    common.sendWorkwxMsg("调用hook" + robot_api[number])
    return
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

    Messages.send_message_to_friend(friend=wxid, message=msg, is_maximize=False)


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
    # 消息处理完毕
    finishProcess(obj["fromUser"], id)
    if data == None and "@" in obj["fromGroup"]:
        name = unprocessMsgs(id, obj)
        url = notiserver + "wechatgroup/id/update"
        r = common._post(
            url,
            {
                "openid": "true",
                "name": name,
                "id": obj["fromGroup"],
                "agent_uid": ower,
            },
        )
        if r["code"] != 0:
            common.sendWorkwxMsg("群设置错误 %s %s" % (name, r["msg"]))
        else:
            common.cursor.execute(
                "insert into wx_group(gid, port, name) values(%s, %s, %s)",
                (obj["fromGroup"], common.tcpport, name),
            )


# 获取未处理消息
def unprocessMsgs(id, base_msg):
    # 获取大于obj的全部消息，收取到最新排序
    common.cursor.execute(
        """select * from wrobot where process=0 and type=1 and id>%s and port=%s order by id desc""",
        # """select * from wrobot where process=0 and type=1 and id>%s and port=%s and content not like '%%@chatroom","fromUser":"%%'""",
        (id, common.tcpport),
    )
    data = common.cursor.fetchall()
    max_cnt = 1

    def relation(msg, msgs):
        if msg["fromGroup"] not in msgs:
            msgs[msg["fromGroup"]] = [msg["content"]]
        else:
            msgs[msg["fromGroup"]].append(msg["content"])
            global max_cnt
            max_cnt = len(msgs[msg["fromGroup"]])

    msgs = {}
    for d in data:
        msg = json.loads(d[3])
        relation(msg, msgs)
    relation(base_msg, msgs)
    # 打开窗口读取列表数据
    return Messages.unprocess_new_message(msgs, max_cnt), msgs


# 邀请进群
def inviteGroup(obj, id, wxid, msg):
    if "谢" in obj["content"] and wxid not in ignoreIds:
        textMsg(wxid, "客气啦~", id)
        return

    # 打开微信获取最新消息
    read_msg_list, msgs = unprocessMsgs(id, obj)
    keys = list(read_msg_list.keys())  # 用户列表名称
    for index in range(len(keys) - 1, -1, -1):
        item = read_msg_list[keys[index]]
        if item['wxid'] == None:  # 处理群
            # 判断群是否设置
            common.cursor.execute(
                "select * from wx_group where name=%s AND port=%s",
                (keys[index], common.tcpport),
            )
            data = common.cursor.fetchone()
            if data == None:
                # 查找
                ids = msgs.keys()
                for gid in ids:
                    if "@chatroom" not in gid:
                        continue
                    common.cursor.execute(
                        "select * from wx_group where name=%s AND port=%s",
                        (keys[index], common.tcpport),
                    )
                    data = common.cursor.fetchone()
                    if data == None:
                        url = notiserver + "wechatgroup/id/update"
                        r = common._post(
                            url,
                            {
                                "openid": "true",
                                "name": keys[index],
                                "id": gid,
                                "agent_uid": ower,
                            },
                        )
                        print("设置群成功", r)
                        break
        else:  # 处理私聊
            msg_list = item['list']
            invalid = True
            for msg in msg_list:
                res = parseGroupInfo(msg)
                if res["code"] == 0:
                    invalid = False
                    r = GroupSettings.invite_others_to_group(
                        group_name=res["data"],
                        friends=[item['wxid']],
                        is_maximize=False,
                    )
                    if r == -1:
                        # 已在群里
                        textMsg(wxid, "您已在" + obj["content"], id)
                        pass
                    elif r == 0:  # 直接邀请没有二次确认
                        textMsg(wxid, "已邀请您进入" + obj["content"], id)
                        pass
                    elif r == 1:  # 邀请时有二次确认
                        pass
            # TODO 从消息里面查找是否是忽略用户
            if invalid:
                textMsg(keys[index], msg, id)


def skipGroup(gid, id):
    common.cursor.execute(
        "select * from wx_group where gid=%s AND port=%s",
        (gid, common.tcpport),
    )
    data = common.cursor.fetchone()
    if data != None:  # 不处理群消息
        seq = '"fromGroup":"' + gid + '","fromUser"'
        common.cursor.execute(
            "update wrobot set process=1 where content LIKE CONCAT('%%', %s, '%%') id>=%s AND port=%s",
            (seq, id, common.tcpport),
        )
        return True
    return False


# 收到消息
def recvMsg(obj, id):
    # 如果已存入数据库则都标记完成
    if skipGroup(obj["fromGroup"], id):
        return 0

    wxid = obj["fromUser"]
    if "ping" in obj["content"]:
        # textMsg(wxid, "pong", id)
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
    inviteGroup(obj, id, wxid, unknown)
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

    wxid, remark = FriendSettings.accept_new_friend()
    common.sendWorkwxMsg("微信%s 收到好友请求" % rotot_name)
    obj = {
        "content": root.getAttribute("content"),
        "fromUser": wxid,
    }
    inviteGroup(obj, id, wxid, welcome)
    finishProcess(wxid, id)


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
                # 群消息暂不处理
                # elif obj["type"] == 10000:
                #     groupInfo(obj, data[0])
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
