# import uiautomation as uia


# wx = uia.WindowControl(searchDepth=1,Name='微信')
# children = [i for i in wx.GetChildren() if not i.ClassName][0]

# MainControl2 = children.GetFirstChildControl()
#         # 三个布局，导航栏(A)、聊天列表(B)、聊天框(C)
#         # _______________
#         # |■|———|    -□×|
#         # | |———|       |
#         # |A| B |   C   |   <--- 微信窗口布局简图示意
#         # | |———|———————|
#         # |=|———|       |
#         # ———————————————
# NavigationBox, SessionBox, ChatBox  = MainControl2.GetChildren()
# print(wx)

# from wxauto import WeChat

# wx = WeChat()

# ---授受好友
# from pywechat.pywechat.WechatAuto import FriendSettings

# FriendSettings.accept_new_friend()

# from pywechat.pywechat.WechatAuto import Messages


# Messages.send_message_to_friend(
#     friend="Locura🦈", message="好友位占满", is_maximize=False
# )
# Messages.forward_message(friends=["文件传输助手"], message="新申请", is_maximize=False)

# ---发送文件
# from pywechat.pywechat.Errors import NoSuchFriendError
# from pywechat.pywechat.WechatAuto import Files

# try:
#     Files.send_file_to_friend(
#         friend="文件传输助手12345",
#         file_path="C:\\Users\\E\\Desktop\\wpic\\09.jpg",
#         is_maximize=False,
#     )
# except NoSuchFriendError as e:
#     print(f"error:{e}")

# ---邀请进群
from pywechat.pywechat.WechatAuto import GroupSettings


r = GroupSettings.invite_others_to_group(
    group_name="音乐节RSS-北京草莓分S", friends=["eee"], is_maximize=False
)

# 发送消息
