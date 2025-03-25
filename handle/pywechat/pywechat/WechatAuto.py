"""
WechatAuto
-------
模块:\n
---------------
Messages: 5种类型的发送消息功能包括:单人单条,单人多条,多人单条,多人多条,转发消息:多人同一条消息\n
Files: 5种类型的发送文件功能包括:单人单个,单人多个,多人单个,多人多个,转发文件:多人同一个文件\n
FriendSettings: 涵盖了PC微信针对某个好友的全部操作\n
GroupSettings: 涵盖了PC微信针对某个群聊的全部操作\n
Contacts:获取微信好友详细信息(昵称,备注,地区，标签,个性签名,共同群聊,微信号,来源),\n
获取微信好友的信息(昵称,备注,微信号),获取微信好友的名称(昵称,备注),获取企业号微信信息(好友名称,企业名称),获取群聊信息(群聊名称与人数)\n
Call: 给某个好友打视频或语音电话\n
AutoReply:包含对指定好友的AI自动回复消息,自动回复指定消息,以及自动接听语音或视频电话\n
WeChatSettings: 修改PC微信设置\n
----------------------------------
函数:\n
函数为上述模块内的所有方法\n
--------------------------------------
使用该pywechat时,你可以导入模块,使用模块内的方法:\n
from pywechat.WechatAuto import Messages\n
Messages.send_messages_to_friend()\n
或者直接导入与方法名一致的函数\n
from pywechat.WechatAuto import send_messages_to_friend\n
send_messages_to_friend()\n
或者将模块重命名后,使用别名.函数名的方式\n
from pywechat import WechatAuto as wechat\n
wechat.send_messages_to_friend(),来进行使用\n
"""

#################################################################
# 微信主界面:
# ==========================================================================================
# 工具栏               |搜索|      |+|添加好友                       ···聊天信息按钮  #
#                                                                                          |
# |头像|                  |                                                                 |
# |聊天|                  |                                                                 |
# |通讯录|     会话列表    |                                                                 |
# |收藏|                  |                   聊天界面                                       |
# |聊天文件|              |                                                                  |
# |朋友圈|                |                                                                  |
# |视频号|                |                                                                  |
# |看一看|                |                                                                  |
# |搜一搜|                |                                                                   |
#      |                 |                                                                  |
#      |                 |                                                                  |
#      |                 |                                                                  |
#      |                 |---------------------------------------------------------          |
# 小程序面板|              |  表情 聊天文件 截图 聊天记录                                        |
# |手机  |                 |                                                                  |
# |设置及其他|             |                                                                  |
# ===========================================================================================|

#########################################依赖环境#####################################
import os
import random
import re
import sys
import time
import json
import pyautogui
from warnings import warn
from .Warnings import LongTextWarning, ChatHistoryNotEnough
from .WechatTools import Tools, mouse, Desktop, FindWindow, IsIconic, keyboard
from .WinSettings import Systemsettings
from .Errors import NoWechat_number_or_Phone_numberError
from .Errors import HaveBeenSetChatonlyError
from .Errors import HaveBeenSetUnseentohimError
from .Errors import HaveBeenSetDontseehimError
from .Errors import PrivacyNotCorrectError
from .Errors import EmptyFileError
from .Errors import EmptyFolderError
from .Errors import NotFileError
from .Errors import NotFolderError
from .Errors import CantCreateGroupError
from .Errors import NoPermissionError
from .Errors import SameNameError
from .Errors import AlreadyCloseError
from .Errors import AlreadyInContactsError
from .Errors import EmptyNoteError
from .Errors import NoChatHistoryError
from .Errors import CantSendEmptyMessageError
from .Errors import WrongParameterError
from .Errors import TimeNotCorrectError
from .Errors import TickleError
from .Errors import ElementNotFoundError
from .Errors import CantReplyToOfficialAccountError
from .Uielements import (
    CheckBoxs,
    Edits,
    Lists,
    Main_window,
    Texts,
    ToolBar,
    Independent_window,
    Buttons,
)
from .WechatTools import match_duration

#######################################################################################
pyautogui.FAILSAFE = False  # 防止鼠标在屏幕边缘处造成的误触


class Messages:
    @staticmethod
    def send_message_to_friend(
        friend: str,
        message: str,
        delay: float = 1,
        tickle: bool = False,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给单个好友或群聊发送单条信息\n
        Args:
            friend:\t好友或群聊备注。格式:friend="好友或群聊备注"\n
            message:\t待发送消息。格式:message="消息"\n
            tickle:\t是否在发送消息或文件后拍一拍好友,默认为False\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            delay:\t发送单条消息延迟,单位:秒/s,默认1s。\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        if len(message) == 0:
            raise CantSendEmptyMessageError
        # 先使用open_dialog_window打开对话框
        chat, main_window = Tools.open_dialog_window(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        if is_maximize:
            main_window.maximize()
        chat.set_focus()
        chat.click_input()
        # 字数超过2000字直接发txt
        if len(message) < 2000:
            Systemsettings.copy_text_to_windowsclipboard(message)
            pyautogui.hotkey("ctrl", "v", _pause=False)
            time.sleep(delay)
            pyautogui.hotkey("alt", "s", _pause=False)
        elif len(message) > 2000:
            Systemsettings.convert_long_text_to_txt(message)
            pyautogui.hotkey("ctrl", "v", _pause=False)
            time.sleep(delay)
            pyautogui.hotkey("alt", "s", _pause=False)
            warn(
                message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                category=LongTextWarning,
            )
        if tickle:
            tickle_friend(
                friend=friend,
                wechat_path=wechat_path,
                is_maximize=True,
                close_wechat=False,
            )
        time.sleep(1)
        if close_wechat:
            main_window.close()

    # 发送链接卡片
    def send_url_msg_to_friend():
        mp = Tools.open_program_pane(wechat_maximize=False, is_maximize=False)
        # 点搜索框
        miniprogram_tab = mp.child_window(
            title="关闭", control_type="Button", found_index=1
        )
        rec = miniprogram_tab.rectangle()
        # 点搜索框
        mouse.click(coords=(rec.right + 30, rec.top + 10))
        Systemsettings.copy_text_to_windowsclipboard("TODO")
        pyautogui.hotkey("ctrl", "v", _pause=False)
        pyautogui.press("enter")
        time.sleep(4.5)
        more = mp.child_window(title="更多", control_type="MenuItem", found_index=0)
        more.click_input()
        # 点更多后转发按钮
        moreItem = mp.child_window(control_type="MenuItem", found_index=0)
        print(moreItem.window_text())
        while moreItem.window_text() != "转发给朋友":
            time.sleep(0.5)
            more.click_input()
            time.sleep(1.5)
            more.click_input()
        moreItem.click_input()
        # TODO 转发给指定人，多个的话先转发给filehelper
        pass

    @staticmethod
    def send_messages_to_friend(
        friend: str,
        messages: list[str],
        tickle: bool = False,
        delay: float = 1,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给单个好友或群聊发送多条信息\n
        Args:
            friend:\t好友或群聊备注。格式:friend="好友或群聊备注"\n
            message:\t待发送消息列表。格式:message=["发给好友的消息1","发给好友的消息2"]\n
            tickle:\t是否在发送消息或文件后拍一拍好友,默认为False\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            delay\t:发送单条消息延迟,单位:秒/s,默认1s。\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        if not messages:
            raise CantSendEmptyMessageError
        # 先使用open_dialog_window打开对话框
        chat, main_window = Tools.open_dialog_window(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        chat.set_focus()
        chat.click_input()
        for message in messages:
            if len(message) == 0:
                main_window.close()
                raise CantSendEmptyMessageError
            if len(message) < 2000:
                Systemsettings.copy_text_to_windowsclipboard(message)
                pyautogui.hotkey("ctrl", "v", _pause=False)
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
            elif len(message) > 2000:
                Systemsettings.convert_long_text_to_txt(message)
                pyautogui.hotkey("ctrl", "v", _pause=False)
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
                warn(
                    message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                    category=LongTextWarning,
                )
        if tickle:
            tickle_friend(
                friend=friend,
                wechat_path=wechat_path,
                is_maximize=True,
                close_wechat=False,
            )
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def send_messages_to_friends(
        friends: list[str],
        messages: list[list[str]],
        tickle: list[bool] = [],
        delay: float = 1,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给多个好友或群聊发送多条信息\n
        Args:
            friends:\t好友或群聊备注列表,格式:firends=["好友1","好友2","好友3"]。\n
            messages:\t待发送消息,格式: message=[[发给好友1的多条消息],[发给好友2的多条消息],[发给好友3的多条信息]]。\n
            tickle:\t是否给每一个好友发送消息或文件后拍一拍好友,格式为:[True,True,False,...]的bool值列表,与friends列表中的每一个好友对应\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            delay:\t发送单条消息延迟,单位:秒/s,默认1s。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        注意!messages与friends长度需一致,并且messages内每一个列表顺序需与friends中好友名称出现顺序一致,否则会出现消息发错的尴尬情况\n
        """
        # 多个好友的发送任务不需要使用open_dialog_window方法了直接在顶部搜索栏搜索,一个一个打开好友的聊天界面，发送消息,这样最高效
        Chats = dict(zip(friends, messages))
        main_window = Tools.open_wechat(
            wechat_path=wechat_path, is_maximize=is_maximize
        )
        i = 0
        for friend in Chats:
            search = main_window.child_window(**Main_window.Search)
            search.click_input()
            Systemsettings.copy_text_to_windowsclipboard(friend)
            pyautogui.hotkey("ctrl", "v", _pause=False)
            time.sleep(1)
            pyautogui.press("enter")
            chat = main_window.child_window(title=friend, control_type="Edit")
            chat.set_focus()
            chat.click_input()
            # 字数在50字以内打字发送,超过50字复制粘贴发送,超过2000字直接发word
            for message in Chats.get(friend):
                if len(message) == 0:
                    main_window.close()
                    raise CantSendEmptyMessageError
                if len(message) < 2000:
                    Systemsettings.copy_text_to_windowsclipboard(message)
                    pyautogui.hotkey("ctrl", "v", _pause=False)
                    time.sleep(delay)
                    pyautogui.hotkey("alt", "s", _pause=False)
                elif len(message) > 2000:
                    Systemsettings.convert_long_text_to_txt(message)
                    pyautogui.hotkey("ctrl", "v", _pause=False)
                    time.sleep(delay)
                    pyautogui.hotkey("alt", "s", _pause=False)
                    warn(
                        message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                        category=LongTextWarning,
                    )
            if tickle:
                if tickle[i]:
                    tickle_friend(
                        friend=friend,
                        wechat_path=wechat_path,
                        is_maximize=True,
                        close_wechat=False,
                    )
                i += 1
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def send_message_to_friends(
        friends: list[str],
        message: list[str],
        tickle: list[bool] = [],
        delay: float = 1,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给每friends中的一个好友或群聊发送message中对应的单条信息\n
        Args:
            friends:\t好友或群聊备注。格式:friends=["好友1","好友2","好友3"]\n
            message:\t待发送消息,格式: message=[发给好友1的多条消息,发给好友2的多条消息,发给好友3的多条消息]。\n
            tickle:\t是否给每一个好友发送消息或文件后拍一拍好友,格式为:[True,True,False,...]的bool值列表,与friends列表中的每一个好友对应\n
            delay:\t发送单条消息延迟,单位:秒/s,默认1s。\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        注意!message与friends长度需一致,并且messages内每一条消息顺序需与friends中好友名称出现顺序一致,否则会出现消息发错的尴尬情况\n
        """
        # 多个好友的发送任务不需要使用open_dialog_window方法了直接在顶部搜索栏搜索,一个一个打开好友的聊天界面，发送消息,这样最高效
        Chats = dict(zip(friends, message))
        main_window = Tools.open_wechat(
            wechat_path=wechat_path, is_maximize=is_maximize
        )
        time.sleep(1)
        i = 0
        for friend in Chats:
            search = main_window.child_window(**Main_window.Search)
            search.click_input()
            Systemsettings.copy_text_to_windowsclipboard(friend)
            pyautogui.hotkey("ctrl", "v", _pause=False)
            time.sleep(1)
            pyautogui.press("enter")
            chat = main_window.child_window(title=friend, control_type="Edit")
            chat.set_focus()
            chat.click_input()
            # 字数在50字以内打字发送,超过50字复制粘贴发送,超过2000字直接发word
            if len(Chats.get(friend)) == 0:
                main_window.close()
                raise CantSendEmptyMessageError
            if len(Chats.get(friend)) < 2000:
                Systemsettings.copy_text_to_windowsclipboard(Chats.get(friend))
                pyautogui.hotkey("ctrl", "v", _pause=False)
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
            elif len(Chats.get(friend)) > 2000:
                Systemsettings.convert_long_text_to_docx(Chats.get(friend))
                pyautogui.hotkey("ctrl", "v", _pause=False)
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
                warn(
                    message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                    category=LongTextWarning,
                )
            if tickle:
                if tickle[i]:
                    tickle_friend(
                        friend=friend,
                        wechat_path=wechat_path,
                        is_maximize=True,
                        close_wechat=False,
                    )
                i += 1
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def forward_message(
        friends: list[str],
        message: str,
        delay: float = 0.2,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给好友转发消息\n
        Args:
            friends:\t好友或群聊备注列表。格式:friends=["好友1","好友2","好友3"]\n
            message:\t待发送消息,格式: message="转发消息"。\n
            delay:\t搜索好友等待时间\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            search_pages:\t在会话列表中查询查找带转发消息的第一个好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """

        def right_click_message():
            chatlist = main_window.child_window(**Main_window.FriendChatList)
            # 查找最新的我自己发的消息,消息发送者不是第一个好友名称的消息
            chats = [
                item
                for item in chatlist.children()
                if len(item.children()[0].children()) > 1
            ]
            chats = [item for item in chats if item.window_text() != "查看更多消息"]
            chats = [
                item
                for item in chats
                if item.children()[0].children()[0].window_text() != friends[0]
            ]
            while (
                not chats
            ):  # while循环中一直等待,地等待发送出后chats就不为0了,此时退出循环
                try:
                    chats = [
                        item
                        for item in chatlist.children()
                        if len(item.children()[0].children()) > 1
                    ]
                    chats = [
                        item for item in chats if item.window_text() != "查看更多消息"
                    ]
                    chats = [
                        item
                        for item in chats
                        if item.children()[0].children()[0].window_text() != friends[0]
                    ]
                except IndexError:
                    pass
            # 右键单击我发送的消息
            button = chats[-1].children()[0].children()[1]
            button.right_click_input()
            menu = main_window.child_window(
                title="",
                class_name="MenuWnd",
                control_type="Menu",
                framework_id="Win32",
            )
            select_contact_window = main_window.child_window(
                **Main_window.SelectContactWindow
            )
            if not select_contact_window.exists():
                while not menu.exists():
                    button.right_click_input()
                    time.sleep(0.2)
            forward = menu.child_window(title="转发...", control_type="MenuItem")
            while not forward.exists():
                main_window.click_input()
                button.right_click_input()
                time.sleep(0.2)
            forward.click_input()
            select_contact_window.child_window(
                **Buttons.MultiSelectButton
            ).click_input()
            send_button = select_contact_window.child_window(
                **Buttons.SendRespectivelyButton
            )
            search_button = select_contact_window.child_window(
                title="搜索", control_type="Edit"
            )
            return search_button, send_button

        if len(message) == 0:
            raise CantSendEmptyMessageError
        chat, main_window = Tools.open_dialog_window(
            friends[0], wechat_path, is_maximize=is_maximize, search_pages=search_pages
        )
        # 超过2000字发txt
        if len(message) < 2000:
            chat.click_input()
            Systemsettings.copy_text_to_windowsclipboard(message)
            pyautogui.hotkey("ctrl", "v", _pause=False)
            time.sleep(delay)
            pyautogui.hotkey("alt", "s", _pause=False)
        elif len(message) > 2000:
            chat.click_input()
            Systemsettings.convert_long_text_to_txt(message)
            pyautogui.hotkey("ctrl", "v", _pause=False)
            time.sleep(delay)
            pyautogui.hotkey("alt", "s", _pause=False)
            warn(
                message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                category=LongTextWarning,
            )
        friends = friends[1:]
        if len(friends) <= 9:
            search_button, send_button = right_click_message()
            for other_friend in friends:
                search_button.click_input()
                Systemsettings.copy_text_to_windowsclipboard(other_friend)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(delay)
                pyautogui.press("enter")
                pyautogui.hotkey("ctrl", "a")
                pyautogui.press("backspace")
                time.sleep(delay)
            send_button.click_input()
        else:
            res = len(friends) % 9
            for i in range(0, len(friends), 9):
                if i + 9 <= len(friends):
                    search_button, send_button = right_click_message()
                    for other_friend in friends[i : i + 9]:
                        search_button.click_input()
                        Systemsettings.copy_text_to_windowsclipboard(other_friend)
                        pyautogui.hotkey("ctrl", "v")
                        time.sleep(delay)
                        pyautogui.press("enter")
                        pyautogui.hotkey("ctrl", "a")
                        pyautogui.press("backspace")
                        time.sleep(delay)
                    send_button.click_input()
                else:
                    pass
            if res:
                search_button, send_button = right_click_message()
                for other_friend in friends[len(friends) - res : len(friends)]:
                    search_button.click_input()
                    Systemsettings.copy_text_to_windowsclipboard(other_friend)
                    pyautogui.hotkey("ctrl", "v")
                    time.sleep(delay)
                    pyautogui.press("enter")
                    pyautogui.hotkey("ctrl", "a")
                    pyautogui.press("backspace")
                    time.sleep(delay)
                send_button.click_input()
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def unprocess_new_message(msgs: dict, max_cnt: int):
        """
        该方法通过角标来查看未处理新消息\n
        Args:
            msgs:\t未处理消息\n
            max_cnt:\t最大未处理消息数\n
        Returns:
            json格式:[{'名称':'好友备注','新消息条数',\d+:'类型':'群聊or个人or公众号','消息':[str]}]\n
        """

        def filterMsgs(list, get_id):
            msgs = []
            last = None
            is_deal = False  # 当get_id时，最后一条消息是否我发出
            list_len = len(list)
            for index in range(list_len):
                item = list[index]
                content = item.children()[0].children()
                if len(content) > 0 and content[0].friendly_class_name() == "Button":
                    msgs.append(item.window_text())
                    last = content[0]
                if (
                    get_id
                    and index == list_len - 1
                    and len(content) == 3
                    and content[2].friendly_class_name() == "Button"
                ):
                    is_deal = True
            # 获取微信号逻辑
            if get_id:
                last.click_input()
                title = main_window.child_window(**Texts.wxid)
                wxid = title.parent().children()[1]
                wxid.click_input(double=True)
                pyautogui.hotkey("ctrl", "c", _pause=False)
                print(wxid.window_text())
                Tools.random_sleep(min=0.2, max=0.4)
                pyautogui.press("esc", _pause=False)
                return msgs, wxid.window_text(), is_deal
            else:
                return msgs, None, False

        def get_msg_list(number, get_id):
            chatList = main_window.child_window(**Main_window.FriendChatList)
            messages = chatList.children(control_type="ListItem")
            Messages, wxid, is_deal = filterMsgs(messages, get_id)
            while len(list(set(Messages))) < number:
                if (
                    check_more_messages_button.exists()
                ):  # 滑动到顶部出现查看新消息标识的按钮,点击后继续向上。
                    Tools.random_sleep(min=0.2, max=0.4)
                    chatList.click_input()
                    for i in range(1, 6):
                        pyautogui.press("pageup", _pause=False)
                        Tools.random_sleep(min=0.2, max=0.4)
                    check_more_messages_button.click_input()
                    Tools.random_sleep(min=0.2, max=0.4)
                    check_more_messages_button = main_window.child_window(
                        **Buttons.CheckMoreMessagesButton
                    )
                else:
                    break
                messages = chatList.children(control_type="ListItem")
                Messages, _, _ = filterMsgs(messages, False)
            Messages = Messages[-number:]  # 从后往前倒数number条消息
            pyautogui.press("End")
            return Messages, wxid, is_deal

        def get_message_content(child, number):
            Messages = []
            child.click_input()
            check_more_messages_button = main_window.child_window(
                **Buttons.CheckMoreMessagesButton
            )
            voice_call_button = main_window.child_window(
                **Buttons.VoiceCallButton
            )  # 语音聊天按钮
            video_call_button = main_window.child_window(
                **Buttons.VideoCallButton
            )  # 视频聊天按钮
            if (
                voice_call_button.exists() and video_call_button.exists()
            ):  # 同时有语音聊天和视频聊天按钮的是个人
                type = "好友"
                Messages, wxid, is_deal = get_msg_list(number, True)
                return Messages, wxid, is_deal
            elif voice_call_button.exists():  # 群消息
                # 判断是否在数据库里面，群名、
                Messages, wxid, _ = get_msg_list(number, False)
                return Messages, "group", True
            return [], None, True

        main_window = Tools.open_wechat(is_maximize=False)
        main_window.set_focus()
        chat_button = main_window.child_window(**ToolBar.Chat)
        chat_button.click_input()
        messageList = main_window.child_window(**Main_window.MessageList)
        keys = list(msgs.keys())
        # 滚动到顶部
        rec = messageList.rectangle()
        Tools.random_sleep(min=0.2, max=0.5)
        mouse.click(coords=(rec.right - 5, rec.top))
        pyautogui.press("Home")
        Tools.random_sleep(min=0.2, max=0.6)
        lists = messageList.children()
        # 先读取keys长度判断跟msgs是否相同不同再往下读取，或者读取到非机器人处理内容为止，(读取有效内容仅右侧头像发出消息)
        read_list = {}
        for index in range(0, len(keys)):
            child = lists[index]
            # 从对话框中获取最多条数
            pane = child.children()[0]
            session = pane.children()
            cnt = len(session)
            if cnt == 3 and session[2].friendly_class_name() == "Edit":  # 带未读条数
                # 获取聊天内容
                num = int(session[2].window_text())
            else:
                num = max_cnt
            msg_list, wxid, is_deal = get_message_content(child, num)
            # 从上往下判断未处理
            if wxid == None:  # 非个人消息不处理
                continue
            elif wxid == "group":  # 群超过2条就不用获取
                read_list[child.window_text()] = {
                    'list': msg_list,
                    'wxid': None,
                }
            else:
                if "wxid_" in wxid:  # 使用正确添加方式
                    wxid = child.window_text()
                if is_deal:  # 已处理状态退出获取
                    break
                read_list[child.window_text()] = {
                    'list': msg_list,
                    'wxid': wxid,
                }
        # 二维数组跟消息对应上
        return read_list


class Files:
    @staticmethod
    def send_file_to_friend(
        friend: str,
        file_path: str,
        with_messages: bool = False,
        messages: list = [],
        messages_first: bool = False,
        delay: float = 1,
        tickle: bool = False,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给单个好友或群聊发送单个文件\n
        Args:
            friend:\t好友或群聊备注。格式:friend="好友或群聊备注"\n
            file_path:\t待发送文件绝对路径。\n
            with_messages:\t发送文件时是否给好友发消息。True发送消息,默认为False\n
            messages:\t与文件一同发送的消息。格式:message=["消息1","消息2","消息3"]\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            delay:\t发送单条信息或文件的延迟,单位:秒/s,默认2s。\n
            tickle:\t是否在发送消息或文件后拍一拍好友,默认为False\n
            messages_first:\t默认先发送文件后发送消息,messages_first设置为True,先发送消息,后发送文件,\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏法搜索好友信息打开聊天界面\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        if len(file_path) == 0:
            raise NotFileError
        if not Systemsettings.is_file(file_path):
            raise NotFileError
        if Systemsettings.is_dirctory(file_path):
            raise NotFileError
        if Systemsettings.is_empty_file(file_path):
            raise EmptyFileError
        chat, main_window = Tools.open_dialog_window(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        chat.set_focus()
        chat.click_input()
        if with_messages and messages:
            if messages_first:
                for message in messages:
                    if len(message) == 0:
                        main_window.close()
                        raise CantSendEmptyMessageError
                    if len(message) < 2000:
                        Systemsettings.copy_text_to_windowsclipboard(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                    elif len(message) > 2000:
                        Systemsettings.convert_long_text_to_txt(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                        warn(
                            message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                            category=LongTextWarning,
                        )
                Systemsettings.copy_file_to_windowsclipboard(file_path=file_path)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
            else:
                Systemsettings.copy_file_to_windowsclipboard(file_path=file_path)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
                for message in messages:
                    if len(message) == 0:
                        main_window.close()
                        raise CantSendEmptyMessageError
                    if len(message) < 2000:
                        Systemsettings.copy_text_to_windowsclipboard(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                    elif len(message) > 2000:
                        Systemsettings.convert_long_text_to_txt(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                        warn(
                            message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                            category=LongTextWarning,
                        )
        else:
            Systemsettings.copy_file_to_windowsclipboard(file_path)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(delay)
            pyautogui.hotkey("alt", "s", _pause=False)
        if tickle:
            tickle_friend(
                friend=friend,
                wechat_path=wechat_path,
                is_maximize=True,
                close_wechat=False,
            )
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def send_files_to_friend(
        friend: str,
        folder_path: str,
        with_messages: bool = False,
        messages: list = [str],
        messages_first: bool = False,
        delay: float = 1,
        tickle: bool = False,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
        search_pages: int = 5,
    ):
        """
        该方法用于给单个好友或群聊发送多个文件\n
        Args:
            friend:\t好友或群聊备注。格式:friend="好友或群聊备注"\n
            folder_path:\t所有待发送文件所处的文件夹的地址。\n
            with_messages:\t发送文件时是否给好友发消息。True发送消息,默认为False。\n
            messages:\t与文件一同发送的消息。格式:message=["消息1","消息2","消息3"]\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。
            delay:\t发送单条信息或文件的延迟,单位:秒/s,默认2s。\n
            tickle:\t是否在发送文件或消息后拍一拍好友,默认为False\n
            messages_first:\t默认先发送文件后发送消息,messages_first设置为True,先发送消息,后发送文件,\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
        close_wechat:任务结束后是否关闭微信,默认关闭\n
        """
        if len(folder_path) == 0:
            raise NotFolderError
        if not Systemsettings.is_dirctory(folder_path):
            raise NotFolderError
        files_in_folder = Systemsettings.get_files_in_folder(folder_path=folder_path)
        if not files_in_folder:
            raise EmptyFolderError

        def send_files():
            if len(files_in_folder) <= 9:
                Systemsettings.copy_files_to_windowsclipboard(
                    filepaths_list=files_in_folder
                )
                pyautogui.hotkey("ctrl", "v")
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
            else:
                files_num = len(files_in_folder)
                rem = len(files_in_folder) % 9
                for i in range(0, files_num, 9):
                    if i + 9 < files_num:
                        Systemsettings.copy_files_to_windowsclipboard(
                            filepaths_list=files_in_folder[i : i + 9]
                        )
                        pyautogui.hotkey("ctrl", "v")
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                if rem:
                    Systemsettings.copy_files_to_windowsclipboard(
                        filepaths_list=files_in_folder[files_num - rem : files_num]
                    )
                    pyautogui.hotkey("ctrl", "v")
                    time.sleep(delay)
                    pyautogui.hotkey("alt", "s", _pause=False)

        chat, main_window = Tools.open_dialog_window(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        chat.set_focus()
        chat.click_input()
        if with_messages and messages:
            if messages_first:
                for message in messages:
                    if len(message) == 0:
                        main_window.close()
                        raise CantSendEmptyMessageError
                    if len(message) < 2000:
                        Systemsettings.copy_text_to_windowsclipboard(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                    elif len(message) > 2000:
                        Systemsettings.convert_long_text_to_txt(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                        warn(
                            message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                            category=LongTextWarning,
                        )
                send_files()
            else:
                send_files()
                for message in messages:
                    if len(message) == 0:
                        main_window.close()
                        raise CantSendEmptyMessageError
                    if len(message) < 2000:
                        Systemsettings.copy_text_to_windowsclipboard(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                    elif len(message) > 2000:
                        Systemsettings.convert_long_text_to_txt(message)
                        pyautogui.hotkey("ctrl", "v", _pause=False)
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                        warn(
                            message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                            category=LongTextWarning,
                        )
        else:
            send_files()
        if tickle:
            tickle_friend(
                friend=friend,
                wechat_path=wechat_path,
                is_maximize=True,
                close_wechat=False,
            )
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def send_file_to_friends(
        friends: list[str],
        file_paths: list[str],
        with_messages: bool = False,
        messages: list[list[str]] = [],
        messages_first: bool = False,
        delay: float = 1,
        tickle: list[bool] = [],
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给每个好友或群聊发送单个不同的文件以及多条消息\n
        Args:
            friends:\t好友或群聊备注。格式:friends=["好友1","好友2","好友3"]\n
            file_paths:\t待发送文件,格式: file=[发给好友1的单个文件,发给好友2的文件,发给好友3的文件]。\n
            with_messages:\t发送文件时是否给好友发消息。True发送消息,默认为False\n
            messages:\t待发送消息,格式:messages=["发给好友1的单条消息","发给好友2的单条消息","发给好友3的单条消息"]
            messages_first:\t先发送消息还是先发送文件.默认先发送文件\n
            delay:\t发送单条消息延迟,单位:秒/s,默认1s。\n
            tickle:\t是否给每一个好友发送消息或文件后拍一拍好友,格式为:[True,True,False,...]的bool值列表,与friends列表中的每一个好友对应\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:微信界面是否全屏,默认全屏。\n
            close_wechat:任务结束后是否关闭微信,默认关闭\n
        注意!messages,filepaths与friends长度需一致,并且messages内每一条消息顺序需与friends中好友名称出现顺序一致,否则会出现消息发错的尴尬情况\n
        """
        for file_path in file_paths:
            file_path = re.sub(r"(?<!\\)\\(?!\\)", r"\\\\", file_path)
            if len(file_path) == 0:
                raise NotFileError
            if not Systemsettings.is_file(file_path):
                raise NotFileError
            if Systemsettings.is_dirctory(file_path):
                raise NotFileError
            if Systemsettings.is_empty_file(file_path):
                raise EmptyFileError
        Files = dict(zip(friends, file_paths))
        main_window = Tools.open_wechat(
            wechat_path=wechat_path, is_maximize=is_maximize
        )
        time.sleep(1)
        # 多个好友的发送任务不需要使用open_dialog_window方法了直接在顶部搜索栏搜索,一个一个打开好友的聊天界面，发送消息,这样最高效
        if with_messages and messages:
            Chats = dict(zip(friends, messages))
            i = 0
            for friend in Files:
                search = main_window.child_window(**Main_window.Search)
                search.click_input()
                Systemsettings.copy_text_to_windowsclipboard(friend)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(0.5)
                pyautogui.press("enter")
                chat = main_window.child_window(title=friend, control_type="Edit")
                chat.set_focus()
                chat.click_input()
                if messages_first:
                    messages = Chats.get(friend)
                    for message in messages:
                        if len(message) == 0:
                            main_window.close()
                            raise CantSendEmptyMessageError
                        if len(message) < 2000:
                            Systemsettings.copy_text_to_windowsclipboard(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                        elif len(message) > 2000:
                            Systemsettings.convert_long_text_to_txt(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                            warn(
                                message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                                category=LongTextWarning,
                            )
                    Systemsettings.copy_file_to_windowsclipboard(Files.get(friend))
                    pyautogui.hotkey("ctrl", "v", _pause=False)
                    time.sleep(delay)
                    pyautogui.hotkey("alt", "s", _pause=False)
                else:
                    Systemsettings.copy_file_to_windowsclipboard(Files.get(friend))
                    pyautogui.hotkey("ctrl", "v", _pause=False)
                    time.sleep(delay)
                    pyautogui.hotkey("alt", "s", _pause=False)
                    messages = Chats.get(friend)
                    for message in messages:
                        if len(message) == 0:
                            main_window.close()
                            raise CantSendEmptyMessageError
                        if len(message) < 2000:
                            Systemsettings.copy_text_to_windowsclipboard(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                        elif len(message) > 2000:
                            Systemsettings.convert_long_text_to_txt(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                            warn(
                                message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                                category=LongTextWarning,
                            )
                if tickle:
                    if tickle[i]:
                        tickle_friend(
                            friend=friend,
                            wechat_path=wechat_path,
                            is_maximize=True,
                            close_wechat=False,
                        )
                    i += 1
        else:
            i = 0
            for friend in Files:
                search = main_window.child_window(**Main_window.Search)
                search.click_input()
                Systemsettings.copy_text_to_windowsclipboard(friend)
                pyautogui.hotkey("ctrl", "v", _pause=False)
                time.sleep(1)
                pyautogui.press("enter")
                chat = main_window.child_window(title=friend, control_type="Edit")
                chat.set_focus()
                chat.click_input()
                Systemsettings.copy_file_to_windowsclipboard(Files.get(friend))
                pyautogui.hotkey("ctrl", "v", _pause=False)
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
                if tickle:
                    if tickle[i]:
                        tickle_friend(
                            friend=friend,
                            wechat_path=wechat_path,
                            is_maximize=True,
                            close_wechat=False,
                        )
                    i += 1
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def send_files_to_friends(
        friends: list[str],
        folder_paths: list[str],
        with_messages: bool = False,
        messages: list[list[str]] = [],
        messages_first: bool = False,
        delay: float = 1,
        tickle: list[bool] = [],
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用于给多个好友或群聊发送多个不同或相同的文件夹内的所有文件\n
        Args:
            friends:\t好友或群聊备注。格式:friends=["好友1","好友2","好友3"]\n
            folder_paths:\t待发送文件夹路径列表,每个文件夹内可以存放多个文件,格式: FolderPath_list=["","",""]\n
            with_messages:\t发送文件时是否给好友发消息。True发送消息,默认为False\n
            message_list:\t待发送消息,格式:message=[[""],[""],[""]]\n
            messages_first:\t先发送消息还是先发送文件,默认先发送文件\n
            delay:\t发送单条消息延迟,单位:秒/s,默认1s。\n
            tickle:\t是否给每一个好友发送消息或文件后拍一拍好友,格式为:[True,True,False,...]的bool值列表,与friends列表中的每一个好友对应\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！\n
            is_maximize:微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        注意! messages,folder_paths与friends长度需一致,并且messages内每一条消息FolderPath_list每一个文件\n
        顺序需与friends中好友名称出现顺序一致,否则会出现消息发错的尴尬情况\n
        """
        for folder_path in folder_paths:
            folder_path = re.sub(r"(?<!\\)\\(?!\\)", r"\\\\", folder_path)
            if len(folder_path) == 0:
                raise NotFolderError
            if not Systemsettings.is_dirctory(folder_path):
                raise NotFolderError

        def send_files(folder_path):
            files_in_folder = Systemsettings.get_files_in_folder(
                folder_path=folder_path
            )
            if len(files_in_folder) <= 9:
                Systemsettings.copy_files_to_windowsclipboard(
                    filepaths_list=files_in_folder
                )
                pyautogui.hotkey("ctrl", "v")
                time.sleep(delay)
                pyautogui.hotkey("alt", "s", _pause=False)
            else:
                files_num = len(files_in_folder)
                rem = len(files_in_folder) % 9
                for i in range(0, files_num, 9):
                    if i + 9 < files_num:
                        Systemsettings.copy_files_to_windowsclipboard(
                            filepaths_list=files_in_folder[i : i + 9]
                        )
                        pyautogui.hotkey("ctrl", "v")
                        time.sleep(delay)
                        pyautogui.hotkey("alt", "s", _pause=False)
                if rem:
                    Systemsettings.copy_files_to_windowsclipboard(
                        filepaths_list=files_in_folder[files_num - rem : files_num]
                    )
                    pyautogui.hotkey("ctrl", "v")
                    time.sleep(delay)
                    pyautogui.hotkey("alt", "s", _pause=False)

        folder_paths = [
            re.sub(r"(?<!\\)\\(?!\\)", r"\\\\", folder_path)
            for folder_path in folder_paths
        ]
        Files = dict(zip(friends, folder_paths))
        main_window = Tools.open_wechat(
            wechat_path=wechat_path, is_maximize=is_maximize
        )
        if with_messages and messages:
            Chats = dict(zip(friends, messages))
            i = 0
            for friend in Files:
                search = main_window.child_window(**Main_window.Search)
                search.click_input()
                Systemsettings.copy_text_to_windowsclipboard(friend)
                pyautogui.hotkey("ctrl", "v")
                time.sleep(0.5)
                pyautogui.press("enter")
                chat = main_window.child_window(title=friend, control_type="Edit")
                chat.set_focus()
                chat.click_input()
                if messages_first:
                    messages = Chats.get(friend)
                    for message in messages:
                        if len(message) == 0:
                            main_window.close()
                            raise CantSendEmptyMessageError
                        if len(message) < 2000:
                            Systemsettings.copy_text_to_windowsclipboard(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                        elif len(message) > 2000:
                            Systemsettings.convert_long_text_to_txt(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                            warn(
                                message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                                category=LongTextWarning,
                            )
                    folder_path = Files.get(friend)
                    send_files(folder_path)
                else:
                    folder_path = Files.get(friend)
                    send_files(folder_path)
                    messages = Chats.get(friend)
                    for message in messages:
                        if len(message) == 0:
                            main_window.close()
                            raise CantSendEmptyMessageError
                        if len(message) < 2000:
                            Systemsettings.copy_text_to_windowsclipboard(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                        elif len(message) > 2000:
                            Systemsettings.convert_long_text_to_txt(message)
                            pyautogui.hotkey("ctrl", "v", _pause=False)
                            time.sleep(delay)
                            pyautogui.hotkey("alt", "s", _pause=False)
                            warn(
                                message=f"微信消息字数上限为2000,超过2000字部分将被省略,该条长文本消息已为你转换为txt发送",
                                category=LongTextWarning,
                            )
                if tickle:
                    if tickle[i]:
                        tickle_friend(
                            friend=friend,
                            wechat_path=wechat_path,
                            is_maximize=True,
                            close_wechat=False,
                        )
                    i += 1
        else:
            i = 0
            for friend in Files:
                search = main_window.child_window(**Main_window.Search)
                search.click_input()
                Systemsettings.copy_text_to_windowsclipboard(friend)
                time.sleep(0.5)
                pyautogui.hotkey("ctrl", "v")
                pyautogui.press("enter")
                chat = main_window.child_window(title=friend, control_type="Edit")
                chat.set_focus()
                chat.click_input()
                folder_path = Files.get(friend)
                send_files(folder_path)
                if tickle:
                    if tickle[i]:
                        tickle_friend(
                            friend=friend,
                            wechat_path=wechat_path,
                            is_maximize=True,
                            close_wechat=False,
                        )
                    i += 1
        time.sleep(1)
        if close_wechat:
            main_window.close()


class FriendSettings:
    """这个模块包括:修改好友备注,获取聊天记录,删除联系人,设为星标朋友,将好友聊天界面置顶\n
    消息免打扰,置顶聊天,清空聊天记录,加入黑名单,推荐给朋友,取消设为星标朋友,取消消息免打扰,\n
    取消置顶聊天,取消聊天界面置顶,移出黑名单,添加好友,通过昵称或备注获取单个或多个好友微信号共计18项功能\n"""

    @staticmethod
    def pin_friend(
        friend: str,
        state: str = "open",
        search_pages: int = 5,
        wechat_path=None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来将好友在会话内置顶或取消置顶\n
        Args:
            friend:\t好友备注。\n
            state:取值为open或close,默认值为open,用来决定置顶或取消置顶好友,state为open时执行置顶操作,state为close时执行取消置顶操作\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        main_window, chat_window = Tools.open_dialog_window(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        Tool_bar = chat_window.child_window(
            found_index=1, title="", control_type="ToolBar"
        )
        Pinbutton = Tool_bar.child_window(**Buttons.PinButton)
        if Pinbutton.exists():
            if state == "open":
                Pinbutton.click_input()
            if state == "close":
                print(f"好友'{friend}'未被置顶,无需取消置顶!")
        else:
            Cancelpinbutton = Tool_bar.child_window(**Buttons.CancelPinButton)
            if state == "open":
                print(f"好友'{friend}'已被置顶,无需置顶!")
            if state == "close":
                Cancelpinbutton.click_input()
        main_window.click_input()
        if close_wechat:
            main_window.close()

    @staticmethod
    def mute_friend_notifications(
        friend: str,
        state: str = "open",
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来开启或关闭好友的消息免打扰\n
        Args:
            friend:好友备注\n
            state:取值为open或close,默认值为open,用来决定开启或关闭好友的消息免打扰设置,state为open时执行开启消息免打扰操作,state为close时执行关闭消息免打扰操作\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        friend_settings_window, main_window = Tools.open_friend_settings(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        mute_checkbox = friend_settings_window.child_window(
            title="消息免打扰", control_type="CheckBox"
        )
        if mute_checkbox.get_toggle_state():
            if state == "open":
                print(f"好友'{friend}'的消息免打扰已开启,无需再开启消息免打扰!")
            if state == "close":
                mute_checkbox.click_input()
            friend_settings_window.close()
            if close_wechat:
                main_window.click_input()
                main_window.close()
        else:
            if state == "open":
                mute_checkbox.click_input()
            if state == "close":
                print(f"好友'{friend}'的消息免打扰未开启,无需再关闭消息免打扰!")
            friend_settings_window.close()
            if close_wechat:
                main_window.click_input()
                main_window.close()

    def accept_new_friend():
        main_window = Tools.open_contacts(is_maximize=False)
        lists = main_window.child_window(**Lists.addFriends)
        if not lists.exists():  # 右侧是资料面板
            more = main_window.child_window(**Buttons.MoreButton, found_index=1)
            panes = (
                more.parent()
                .parent()
                .parent()
                .parent()
                .parent()
                .parent()
                .parent()
                .children()
            )
            back = panes[0].children()[0]
            back.click_input()
            Tools.random_sleep(min=0.3, max=0.5)
            lists = main_window.child_window(**Lists.addFriends)
        Tools.random_sleep(min=0.3, max=0.5)
        children = lists.children(control_type="ListItem")
        for child in children:
            pane = child.children()[0]
            ac = pane.children(title="接受", control_type="Button")
            # TODO 是否等于最近添加的人
            if len(ac) > 0:
                btn = ac[0]
                # 点接受
                Tools.random_sleep(min=0.2, max=0.5)
                btn.click_input()
                # 开放权限
                acceptFriend = main_window.child_window(
                    **Independent_window.AcceptFriendWindow
                )
                if random.choice([True, False]):
                    permission = acceptFriend.child_window(
                        title="仅聊天", control_type="CheckBox", found_index=0
                    )
                    Tools.random_sleep(min=0.2, max=0.4)
                    permission.click_input()
                permission = acceptFriend.child_window(**CheckBoxs.friendPermission)
                Tools.random_sleep(min=0.2, max=0.5)
                permission.click_input()
                # 同意好友
                confirm = acceptFriend.child_window(**Buttons.ConfirmButton)
                Tools.random_sleep(min=0.2, max=0.5)
                confirm.click_input()
                # 间隔时间点击进入个人信息页
                Tools.random_sleep(min=3, max=5)
                # 添加好友时备注
                intro = pane.children(control_type="Pane")[0]
                panes = intro.children(control_type="Pane")
                txts = panes[1].children(control_type="Text")
                txts[0].click_input()
                remark = txts[0].window_text()
                # 如果直接邀请进群需要获取微信号
                widtitle = main_window.child_window(**Texts.wxid)
                widparent = widtitle.parent()
                wid = widparent.children()
                widstr = wid[1].window_text()
                if "wxid_" in widstr:  # 使用微信昵称
                    key = child.window_text()
                else:
                    key = widstr
                # 直接发送还会在对话框搜索
                # send = main_window.child_window(**Buttons.SendMessage)
                # send.click_input()
                print("邀请时搜索字段", key)
                return key, remark

        Tools.random_sleep(min=0.2, max=0.5)
        pass

    @staticmethod
    def sticky_friend_on_top(
        friend: str,
        state: str = "open",
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来开启或关闭好友的聊天置顶\n
        Args:
            friend:\t好友备注\n
            state:取值为open或close,默认值为open,用来决定开启或关闭好友的聊天置顶设置,state为open时执行开启聊天置顶操作,state为close时执行关闭消息免打扰操作\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        friend_settings_window, main_window = Tools.open_friend_settings(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        sticky_on_top_checkbox = friend_settings_window.child_window(
            title="置顶聊天", control_type="CheckBox"
        )
        if sticky_on_top_checkbox.get_toggle_state():
            if state == "open":
                print(f"好友'{friend}'的置顶聊天已开启,无需再设为置顶聊天")
            if state == "close":
                sticky_on_top_checkbox.click_input()
            friend_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
        else:
            if state == "open":
                sticky_on_top_checkbox.click_input()
            if state == "close":
                print(f"好友'{friend}'的置顶聊天未开启,无需再取消置顶聊天")
            friend_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

    @staticmethod
    def clear_friend_chat_history(
        friend: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来清空与好友的聊天记录\n
        Args:
            friend:\t好友备注\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n

        """
        friend_settings_window, main_window = Tools.open_friend_settings(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        clear_chat_history_button = friend_settings_window.child_window(
            **Buttons.ClearChatHistoryButton
        )
        clear_chat_history_button.click_input()
        confirm_button = main_window.child_window(
            **Buttons.ConfirmEmptyChatHistoryButon
        )
        confirm_button.click_input()
        if close_wechat:
            main_window.close()

    @staticmethod
    def delete_friend(
        friend: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来删除好友\n
        Args:
            friend:好友备注\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path\t:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        menu, friend_settings_window, main_window = Tools.open_friend_settings_menu(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        delete_friend_item = menu.child_window(
            title="删除联系人", control_type="MenuItem"
        )
        delete_friend_item.click_input()
        confirm_window = friend_settings_window.child_window(
            class_name="WeUIDialog", title="", control_type="Pane"
        )
        confirm_buton = confirm_window.child_window(**Buttons.ConfirmButton)
        confirm_buton.click_input()
        time.sleep(1)
        if close_wechat:
            main_window.close()

    @staticmethod
    def add_new_friend(
        phone_number: str = None,
        wechat_number: str = None,
        request_content: str = None,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来添加新朋友\n
        Args:
            phone_number:\t手机号\n
            wechat_number:\t微信号\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        注意:手机号与微信号至少要有一个!\n
        """
        desktop = Desktop(**Independent_window.Desktop)
        main_window = Tools.open_contacts(wechat_path, is_maximize=is_maximize)
        add_friend_button = main_window.child_window(**Buttons.AddNewFriendButon)
        add_friend_button.click_input()
        search_new_friend_bar = main_window.child_window(
            **Main_window.SearchNewFriendBar
        )
        search_new_friend_bar.click_input()
        if phone_number and not wechat_number:
            Systemsettings.copy_text_to_windowsclipboard(phone_number)
            pyautogui.hotkey("ctrl", "v")
        elif wechat_number and phone_number:
            Systemsettings.copy_text_to_windowsclipboard(wechat_number)
            pyautogui.hotkey("ctrl", "v")
        elif not phone_number and wechat_number:
            Systemsettings.copy_text_to_windowsclipboard(wechat_number)
            pyautogui.hotkey("ctrl", "v")
        else:
            if close_wechat:
                main_window.close()
            raise NoWechat_number_or_Phone_numberError
        search_new_friend_result = main_window.child_window(
            **Main_window.SearchNewFriendResult
        )
        search_new_friend_result.child_window(
            title_re="搜索", control_type="Text"
        ).click_input()
        time.sleep(1.5)
        profile_pane = desktop.window(**Independent_window.ContactProfileWindow)
        add_to_contacts = profile_pane.child_window(**Buttons.AddToContactsButton)
        if add_to_contacts.exists():
            add_to_contacts.click_input()
            add_friend_request_window = main_window.child_window(
                **Main_window.AddFriendRequestWindow
            )
            if add_friend_request_window.exists():
                if request_content:
                    request_content_edit = add_friend_request_window.child_window(
                        title_re="我是", control_type="Edit"
                    )
                    request_content_edit.click_input()
                    pyautogui.hotkey("ctrl", "a")
                    pyautogui.press("backspace")
                    request_content_edit = add_friend_request_window.child_window(
                        title="", control_type="Edit", found_index=0
                    )
                    Systemsettings.copy_text_to_windowsclipboard(request_content)
                    pyautogui.hotkey("ctrl", "v")
                    confirm_button = add_friend_request_window.child_window(
                        **Buttons.ConfirmButton
                    )
                    confirm_button.click_input()
                    time.sleep(3)
                    cancel_button = main_window.child_window(
                        title="取消", control_type="Button", found_index=0
                    )
                    cancel_button.click_input()
                    if close_wechat:
                        main_window.close()
                else:
                    confirm_button = add_friend_request_window.child_window(
                        **Buttons.ConfirmButton
                    )
                    confirm_button.click_input()
                    time.sleep(3)
                    cancel_button = main_window.child_window(
                        title="取消", control_type="Button", found_index=0
                    )
                    cancel_button.click_input()
                    if close_wechat:
                        main_window.close()
        else:
            time.sleep(1)
            profile_pane.close()
            if close_wechat:
                main_window.close()
            raise AlreadyInContactsError

    @staticmethod
    def change_friend_remark_and_tag(
        friend: str,
        remark: str,
        tag: str = None,
        description: str = None,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来修改好友备注和标签\n
        Args:
            friend:\t好友备注\n
            tag:标签名\n
            description:描述\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        if friend == remark:
            raise SameNameError
        menu, friend_settings_window, main_window = Tools.open_friend_settings_menu(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        change_remark = menu.child_window(
            title="设置备注和标签", control_type="MenuItem"
        )
        change_remark.click_input()
        sessionchat = friend_settings_window.child_window(
            title="设置备注和标签", class_name="WeUIDialog", framework_id="Win32"
        )
        remark_edit = sessionchat.child_window(title=friend, control_type="Edit")
        remark_edit.click_input()
        pyautogui.hotkey("ctrl", "a")
        pyautogui.press("backspace")
        remark_edit = sessionchat.child_window(control_type="Edit", found_index=0)
        Systemsettings.copy_text_to_windowsclipboard(remark)
        pyautogui.hotkey("ctrl", "v")
        if tag:
            tag_set = sessionchat.child_window(**Buttons.TagEditButton)
            tag_set.click_input()
            confirm_pane = main_window.child_window(**Main_window.SetTag)
            edit = confirm_pane.child_window(title="设置标签", control_type="Edit")
            edit.click_input()
            Systemsettings.copy_text_to_windowsclipboard(tag)
            pyautogui.hotkey("ctrl", "v")
            confirm_pane.child_window(**Buttons.ConfirmButton).click_input()
        if description:
            description_edit = sessionchat.child_window(
                control_type="Edit", found_index=1
            )
            description_edit.click_input()
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            Systemsettings.copy_text_to_windowsclipboard(description)
            pyautogui.hotkey("ctrl", "v")
        confirm = sessionchat.child_window(**Buttons.ConfirmButton)
        confirm.click_input()
        friend_settings_window.close()
        main_window.click_input()
        if close_wechat:
            main_window.close()

    @staticmethod
    def add_friend_to_blacklist(
        friend: str,
        state: str = "open",
        search_pages: int = 0,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来将好友添加至黑名单\n
        Args:
            friend:\t好友备注\n
            state:\t取值为open或close,默认值为open,用来决定是否将好友添加至黑名单,state为open时执行将好友加入黑名单操作,state为close时执行将好友移出黑名单操作。\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为0,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        menu, friend_settings_window, main_window = Tools.open_friend_settings_menu(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        blacklist = menu.child_window(title="加入黑名单", control_type="MenuItem")
        if blacklist.exists():
            if state == "open":
                blacklist.click_input()
                confirm_window = friend_settings_window.child_window(
                    class_name="WeUIDialog", title="", control_type="Pane"
                )
                confirm_buton = confirm_window.child_window(**Buttons.ConfirmButton)
                confirm_buton.click_input()
            if state == "close":
                print(f'好友"{friend}"未处于黑名单中,无需移出黑名单!')
            friend_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
        else:
            move_out_of_blacklist = menu.child_window(
                title="移出黑名单", control_type="MenuItem"
            )
            if state == "close":
                move_out_of_blacklist.click_input()
            if state == "open":
                print(f'好友"{friend}"已位于黑名单中,无需添加至黑名单!')
            friend_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

    @staticmethod
    def set_friend_as_star_friend(
        friend: str,
        state: str = "open",
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来将好友设置为星标朋友\n
        Args:
            friend:好友备注。\n
            state:\t取值为open或close,默认值为open,用来决定是否将好友设为星标朋友,state为open时执行将好友设为星标朋友操作,state为close时执行不再将好友设为星标朋友\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        menu, friend_settings_window, main_window = Tools.open_friend_settings_menu(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        star = menu.child_window(title="设为星标朋友", control_type="MenuItem")
        if star.exists():
            if state == "open":
                star.click_input()
            if state == "close":
                print(f"好友'{friend}'未被设为星标朋友,无需操作！")
            friend_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
        else:
            cancel_star = menu.child_window(
                title="不再设为星标朋友", control_type="MenuItem"
            )
            if state == "open":
                print(f"好友'{friend}'已被设为星标朋友,无需操作！")
            if state == "close":
                cancel_star.click_input()
            friend_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

    @staticmethod
    def change_friend_privacy(
        friend: str,
        privacy: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来修改好友权限\n
        Args:
            friend:好友备注。\n
            privacy:好友权限,共有：'仅聊天',"聊天、朋友圈、微信运动等",'不让他（她）看',"不看他（她）"四种\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:微信界面是否全屏,默认全屏。\n
            close_wechat:任务结束后是否关闭微信,默认关闭\n
        """
        privacy_rights = [
            "仅聊天",
            "聊天、朋友圈、微信运动等",
            "不让他（她）看",
            "不看他（她）",
        ]
        if privacy not in privacy_rights:
            raise PrivacyNotCorrectError
        menu, friend_settings_window, main_window = Tools.open_friend_settings_menu(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        privacy_button = menu.child_window(
            title="设置朋友权限", control_type="MenuItem"
        )
        privacy_button.click_input()
        privacy_window = friend_settings_window.child_window(
            title="朋友权限", class_name="WeUIDialog", framework_id="Win32"
        )
        if privacy == "仅聊天":
            only_chat = privacy_window.child_window(
                title="仅聊天", control_type="CheckBox"
            )
            if only_chat.get_toggle_state():
                privacy_window.close()
                friend_settings_window.close()
                main_window.click_input()
                if close_wechat:
                    main_window.close()
                raise HaveBeenSetChatonlyError(f"好友'{friend}'权限已被设置为仅聊天")
            else:
                only_chat.click_input()
                sure_button = privacy_window.child_window(**Buttons.ConfirmButton)
                sure_button.click_input()
                friend_settings_window.close()
                if close_wechat:
                    main_window.close()
        elif privacy == "聊天、朋友圈、微信运动等":
            open_chat = privacy_window.child_window(
                title="聊天、朋友圈、微信运动等", control_type="CheckBox"
            )
            if open_chat.get_toggle_state():
                privacy_window.close()
                friend_settings_window.close()
                main_window.click_input()
                if close_wechat:
                    main_window.close()
            else:
                open_chat.click_input()
                sure_button = privacy_window.child_window(**Buttons.ConfirmButton)
                sure_button.click_input()
                friend_settings_window.close()
                if close_wechat:
                    main_window.close()
        else:
            if privacy == "不让他（她）看":
                unseen_to_him = privacy_window.child_window(
                    title="", control_type="CheckBox", found_index=0
                )
                if unseen_to_him.exists():
                    if unseen_to_him.get_toggle_state():
                        privacy_window.close()
                        friend_settings_window.close()
                        main_window.click_input()
                        if close_wechat:
                            main_window.close()
                        raise HaveBeenSetUnseentohimError(
                            f"好友 {friend}权限已被设置为不让他（她）看"
                        )
                    else:
                        unseen_to_him.click_input()
                        sure_button = privacy_window.child_window(
                            **Buttons.ConfirmButton
                        )
                        sure_button.click_input()
                        friend_settings_window.close()
                        if close_wechat:
                            main_window.close()
                else:
                    privacy_window.close()
                    friend_settings_window.close()
                    main_window.click_input()
                    if close_wechat:
                        main_window.close()
                    raise HaveBeenSetChatonlyError(
                        f"好友 {friend}已被设置为仅聊天,无法设置为不让他（她）看\n若需将其设置为不让他（她）看,请先将好友设置为：\n聊天、朋友圈、微信运动等"
                    )
            if privacy == "不看他（她）":
                dont_see_him = privacy_window.child_window(
                    title="", control_type="CheckBox", found_index=1
                )
                if dont_see_him.exists():
                    if dont_see_him.get_toggle_state():
                        privacy_window.close()
                        friend_settings_window.close()
                        main_window.click_input()
                        if close_wechat:
                            main_window.close()
                        raise HaveBeenSetDontseehimError(
                            f"好友 {friend}权限已被设置为不看他（她）"
                        )
                    else:
                        dont_see_him.click_input()
                        sure_button = privacy_window.child_window(
                            **Buttons.ConfirmButton
                        )
                        sure_button.click_input()
                        friend_settings_window.close()
                        if close_wechat:
                            main_window.close()
                else:
                    privacy_window.close()
                    friend_settings_window.close()
                    main_window.click_input()
                    if close_wechat:
                        main_window.close()
                    raise HaveBeenSetChatonlyError(
                        f"好友 {friend}已被设置为仅聊天,无法设置为不看他（她）\n若需将其设置为不看他（她）,请先将好友设置为：\n聊天、朋友圈、微信运动等"
                    )

    @staticmethod
    def share_contact(
        friend: str,
        others: list[str],
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来推荐好友给其他人\n
        Args:
            friend:\t被推荐好友备注\n
            others:\t推荐人备注列表\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        menu, friend_settings_window, main_window = Tools.open_friend_settings_menu(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        share_contact_choice1 = menu.child_window(
            title="推荐给朋友", control_type="MenuItem"
        )
        share_contact_choice2 = menu.child_window(
            title="把他推荐给朋友", control_type="MenuItem"
        )
        share_contact_choice3 = menu.child_window(
            title="把她推荐给朋友", control_type="MenuItem"
        )
        if share_contact_choice1.exists():
            share_contact_choice1.click_input()
        if share_contact_choice2.exists():
            share_contact_choice2.click_input()
        if share_contact_choice3.exists():
            share_contact_choice3.click_input()
        select_contact_window = main_window.child_window(
            **Main_window.SelectContactWindow
        )
        if len(others) > 1:
            multi = select_contact_window.child_window(**Buttons.MultiSelectButton)
            multi.click_input()
            send = select_contact_window.child_window(**Buttons.SendRespectivelyButton)
        else:
            send = select_contact_window.child_window(**Buttons.SendButton)
        search = select_contact_window.child_window(title="搜索", control_type="Edit")
        for other_friend in others:
            search.click_input()
            Systemsettings.copy_text_to_windowsclipboard(other_friend)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.5)
            pyautogui.press("enter")
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            time.sleep(0.5)
        send.click_input()
        friend_settings_window.close()
        if close_wechat:
            main_window.close()

    @staticmethod
    def get_friend_wechat_number(
        friend: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法根据微信备注获取单个好友的微信号\n
        Args:
            friend:\t好友备注。\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:微信界面是否全屏,默认全屏。\n
            close_wechat:任务结束后是否关闭微信,默认关闭\n
        """
        profile_window, main_window = Tools.open_friend_profile(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        wechat_number = profile_window.child_window(
            control_type="Text", found_index=4
        ).window_text()
        profile_window.close()
        if close_wechat:
            main_window.close()
        return wechat_number

    @staticmethod
    def get_friends_wechat_numbers(
        friends: list[str],
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法根据微信备注获取多个好友微信号\n
        Args:
            friends:\t所有待获取微信号的好友的备注列表。\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        wechat_numbers = []
        for friend in friends:
            profile_window, main_window = Tools.open_friend_profile(
                friend=friend, wechat_path=wechat_path, is_maximize=is_maximize
            )
            wechat_number = profile_window.child_window(
                control_type="Text", found_index=4
            ).window_text()
            wechat_numbers.append(wechat_number)
            profile_window.close()
        wechat_numbers = dict(zip(friends, wechat_numbers))
        if close_wechat:
            main_window.close()
        return wechat_numbers

    @staticmethod
    def tickle_friend(
        friend: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来拍一拍好友\n
        Args:
            friend:好友备注\n
            search_pages:在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏法搜索好友信息打开聊天界面\n
            wechat_path:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:微信界面是否全屏,默认全屏。\n
            close_wechat:任务结束后是否关闭微信,默认关闭\n
        """
        chat, main_window = Tools.open_dialog_window(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )

        def find_firend_button_in_chat_history():
            chatlist = main_window.child_window(**Main_window.FriendChatList)
            if len(chatlist.children()) == 0:
                chat.close()
                main_window.close()
                raise NoChatHistoryError(
                    f"你还未与{friend}聊天,只有互相聊天后才可以拍一拍哦！"
                )
            else:
                chatlist = main_window.child_window(**Main_window.FriendChatList)
                buttons = chatlist.descendants(title=friend, control_type="Button")
                return buttons

        def find_latest_chat_in_chat_history():
            # 在聊天记录中查找好友最后一次发言
            ChatMessage = main_window.child_window(**Buttons.ChatMessageButton)
            if ChatMessage.exists():  # 文件传输助手或公众号没有右侧三个点的聊天信息按钮
                ChatMessage.click_input()
                friend_settings_window = main_window.child_window(
                    **Main_window.FriendSettingsWindow
                )
                chat_history_button = friend_settings_window.child_window(
                    **Buttons.ChatHistoryButton
                )
                chat_history_button.click_input()
                time.sleep(0.5)
                desktop = Desktop(**Independent_window.Desktop)
                chat_history_window = desktop.window(
                    **Independent_window.ChatHistoryWindow, title=friend
                )
                rec = chat_history_window.rectangle()
                mouse.click(coords=(rec.right - 8, rec.bottom - 8))
                contentlist = chat_history_window.child_window(
                    title="全部", control_type="List"
                )
                if not contentlist.exists():
                    chat_history_window.close()
                    main_window.close()
                    raise NoChatHistoryError(
                        f"你还未与{friend}聊天,只有互相聊天后才可以拍一拍哦！"
                    )
                friend_chat = contentlist.child_window(
                    control_type="Button", title=friend, found_index=0
                )
                friend_message = None
                for _ in range(20):
                    if friend_chat.exists():
                        friend_message = friend_chat.parent().descendants(
                            title=friend, control_type="Text"
                        )[0]
                        break
                    else:
                        pyautogui.press("pageup", _pause=False)
                if friend_message:
                    friend_message.double_click_input()
                    chat_history_window.close()
                else:
                    chat_history_window.close()
                    main_window.close()
                    raise TickleError(
                        f"你与好友{friend}最近的聊天记录中没有找到最新消息,无法拍一拍对方!"
                    )
            else:
                main_window.close()
                raise TickleError("非正常聊天好友,可能是文件传输助手,无法拍一拍对方!")

        buttons = find_firend_button_in_chat_history()
        if buttons:
            if buttons[-1].is_visible():
                buttons[-1].right_click_input()
                tickle = main_window.child_window(**Main_window.Tickle)
                tickle.click_input()
            else:
                find_latest_chat_in_chat_history()
                buttons = find_firend_button_in_chat_history()
                if buttons[-1].is_visible():
                    buttons[-1].right_click_input()
                    tickle = main_window.child_window(**Main_window.Tickle)
                    tickle.click_input()
        else:
            find_latest_chat_in_chat_history()
            buttons = find_firend_button_in_chat_history()
            if buttons[-1].is_visible():
                buttons[-1].right_click_input()
                tickle = main_window.child_window(**Main_window.Tickle)
                tickle.click_input()
        if close_wechat:
            chat.close()

    @staticmethod
    def get_chat_history(
        friend: str,
        number: int = 10,
        capture_screen: bool = False,
        folder_path: str = None,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来获取好友或群聊的聊天记录\n
        Args:
            friend:\t好友或群聊备注或昵称\n
            number:\t待获取的聊天记录条数,默认10条\n
            capture_scren:\t聊天记录是否截屏,默认不截屏\n
            folder_path:\t存放聊天记录截屏图片的文件夹路径\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:微信界面是否全屏,默认全屏。\n
            close_wechat:任务结束后是否关闭微信,默认关闭\n'
        """
        if capture_screen and folder_path:
            folder_path = re.sub(r"(?<!\\)\\(?!\\)", r"\\\\", folder_path)
            if not Systemsettings.is_dirctory(folder_path):
                raise NotFolderError(
                    r"给定路径不是文件夹!无法保存聊天记录截图,请重新选择文件夹！"
                )

        def get_info(contentList):
            content = []
            messages = contentList.children(title="", control_type="ListItem")
            who = [
                message.descendants(control_type="Text")[0].window_text()
                for message in messages
            ]
            time = [
                message.descendants(control_type="Text")[1].window_text()
                for message in messages
            ]
            for message in messages:
                if message.window_text() == "[图片]":
                    content.append("图片消息")
                elif "视频" in message.window_text():
                    content.append("视频消息")
                elif message.window_text() == "[动画表情]":
                    content.append("动画表情")
                elif message.window_text() == "[文件]":
                    filename = message.descendants(control_type="Text")[2].texts()[0]
                    content.append(f"文件:{filename}")
                elif "[语音]" in message.window_text():
                    content.append("语音消息")
                else:
                    texts = message.descendants(control_type="Text")
                    texts = [text.window_text() for text in texts]
                    if "微信转账" in texts:
                        index = texts.index("微信转账")
                        content.append(f"微信转账:{texts[index-2]}:{texts[index-1]}")
                    else:
                        content.append(texts[2])
            chat_history = list(zip(who, time, content))
            return chat_history

        pages = number // 5 + 2
        chat_history_window = Tools.open_chat_history(
            friend=friend,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            close_wechat=close_wechat,
            search_pages=search_pages,
        )[0]
        rec = chat_history_window.rectangle()
        mouse.click(coords=(rec.right - 10, rec.bottom - 10))
        pyautogui.press("End")
        chat_history = []
        contentList = chat_history_window.child_window(
            title="全部", control_type="List"
        )
        if not contentList.exists():
            chat_history_window.close()
            raise NoChatHistoryError(f"你还未与{friend}聊天,无法获取聊天记录")
        for _ in range(1, pages + 1):
            info = get_info(contentList)
            chat_history.extend(info)
            pyautogui.keyDown("pageup", _pause=False)
        pyautogui.press("END")
        if capture_screen:
            for i in range(1, pages + 1):
                chat_history_image = contentList.capture_as_image()
                if folder_path:
                    pic_path = os.path.abspath(
                        os.path.join(folder_path, f"与{friend}的聊天记录{i}.png")
                    )
                    chat_history_image.save(pic_path)
                else:
                    chat_history_image.save(f"与{friend}的聊天记录{i}.png")
                pyautogui.keyDown("pageup", _pause=False)
        if len(chat_history) < number:
            warn(
                message=f"你与{friend}的聊天记录不足{number}",
                category=ChatHistoryNotEnough,
            )
            chat_history_json = json.dumps(chat_history, ensure_ascii=False, indent=4)
        else:
            chat_history_json = json.dumps(
                chat_history[0:number], ensure_ascii=False, indent=4
            )
        chat_history_window.close()
        return chat_history_json


class GroupSettings:

    @staticmethod
    def pin_group(
        group_name: str,
        state: str = "open",
        search_pages: int = 5,
        wechat_path=None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来将群聊在会话内置顶或取消置顶\n
        Args:
            group_name:\t群聊备注。\n
            state:取值为open或close,默认值为open,用来决定置顶或取消置顶群聊,state为open时执行置顶操作,state为close时执行取消置顶操作\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        main_window, chat_window = Tools.open_dialog_window(
            friend=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        Tool_bar = chat_window.child_window(
            found_index=1, title="", control_type="ToolBar"
        )
        Pinbutton = Tool_bar.child_window(**Buttons.PinButton)
        if Pinbutton.exists():
            if state == "open":
                Pinbutton.click_input()
            if state == "close":
                print(f"群聊'{group_name}'未被置顶,无需取消置顶!")
        else:
            Cancelpinbutton = Tool_bar.child_window(**Buttons.CancelPinButton)
            if state == "open":
                print(f"群聊'{group_name}'已被置顶,无需置顶!")
            if state == "close":
                Cancelpinbutton.click_input()
        main_window.click_input()
        if close_wechat:
            main_window.close()

    def get_group_name(msgs):
        main_window = Tools.open_wechat(is_maximize=False)
        main_window.set_focus()
        chat_button = main_window.child_window(**ToolBar.Chat)
        chat_button.click_input()
        messageList = main_window.child_window(**Main_window.MessageList)
        # 滚动到顶部
        rec = messageList.rectangle()
        Tools.random_sleep(min=0.2, max=0.5)
        mouse.click(coords=(rec.right - 5, rec.top))
        pyautogui.press("Home")
        Tools.random_sleep(min=0.2, max=0.6)
        lists = messageList.children()
        keys = list(msgs.keys())
        child = lists[len(keys) - 1]
        child.click_input()
        name = child.window_text()
        main_window.close()
        return name

    @staticmethod
    def create_group_chat(
        friends: list[str],
        group_name: str = None,
        wechat_path: str = None,
        is_maximize: bool = True,
        messages: list = [str],
        close_wechat: bool = True,
    ):
        """
        该方法用来新建群聊\n
        Args:
            friends:\t新群聊的好友备注列表。\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
            messages:\t建群后是否发送消息,messages非空列表,在建群后会发送消息\n
        """
        if len(friends) <= 2:
            raise CantCreateGroupError
        main_window = Tools.open_wechat(
            wechat_path=wechat_path, is_maximize=is_maximize
        )
        cerate_group_chat_button = main_window.child_window(
            title="发起群聊", control_type="Button"
        )
        cerate_group_chat_button.click_input()
        Add_member_window = main_window.child_window(**Main_window.AddMemberWindow)
        for member in friends:
            search = Add_member_window.child_window(title="搜索", control_type="Edit")
            search.click_input()
            Systemsettings.copy_text_to_windowsclipboard(member)
            pyautogui.hotkey("ctrl", "v")
            pyautogui.press("enter")
            pyautogui.press("backspace")
            time.sleep(2)
        confirm = Add_member_window.child_window(Buttons.CompleteButton)
        confirm.click_input()
        time.sleep(10)
        if messages:
            group_edit = main_window.child_window(**Main_window.CurrentChatWindow)
            for message in message:
                Systemsettings.copy_text_to_windowsclipboard(message)
                pyautogui.hotkey("ctrl", "v")
                pyautogui.hotkey("alt", "s", _pause=False)
        if group_name:
            chat_message = main_window.child_window(**Buttons.ChatMessageButton)
            chat_message.click_input()
            group_settings_window = main_window.child_window(
                **Main_window.GroupSettingsWindow
            )
            change_group_name_button = group_settings_window.child_window(
                **Buttons.ChangeGroupNameButton
            )
            change_group_name_button.click_input()
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            change_group_name_edit = group_settings_window.child_window(
                control_type="Edit", class_name="EditWnd", framework_id="Win32"
            )
            change_group_name_edit.click_input()
            Systemsettings.copy_text_to_windowsclipboard(group_name)
            pyautogui.hotkey("ctrl", "v")
            pyautogui.press("enter")
            group_settings_window.close()
        if close_wechat:
            main_window.close()

    @staticmethod
    def change_group_name(
        group_name: str,
        change_name: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来修改群聊名称\n
        Args:
            group_name:群聊名称\n
            change_name:待修改的名称\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:微信界面是否全屏,默认全屏。\n
            close_wechat:任务结束后是否关闭微信,默认关闭\n
        """
        if group_name == change_name:
            raise SameNameError(f"待修改的群名需与先前的群名不同才可修改！")
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        text = group_chat_settings_window.child_window(
            title="仅群主或管理员可以修改", control_type="Text"
        )
        if text.exists():
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
            raise NoPermissionError(
                f"你不是'{group_name}'的群主或管理员,无权修改群聊名称"
            )
        else:
            change_group_name_button = group_chat_settings_window.child_window(
                **Buttons.ChangeGroupNameButton
            )
            change_group_name_button.click_input()
            change_group_name_edit = group_chat_settings_window.child_window(
                control_type="Edit", class_name="EditWnd", framework_id="Win32"
            )
            change_group_name_edit.click_input()
            time.sleep(0.5)
            pyautogui.press("end")
            time.sleep(0.5)
            for _ in range(35):
                pyautogui.press("backspace")
            time.sleep(0.5)
            Systemsettings.copy_text_to_windowsclipboard(change_name)
            pyautogui.hotkey("ctrl", "v")
            pyautogui.press("enter")
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

    @staticmethod
    def mute_group_notifications(
        group_name: str,
        state: str = "open",
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来开启或关闭群聊消息免打扰\n
        Args:
            group_name:\t群聊名称\n
            state:\t取值为open或close,默认值为open,用来决定是否对该群开启消息免打扰,state为open时执行将开启消息免打扰操作,state为close时执行关闭消息免打扰\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        mute_checkbox = group_chat_settings_window.child_window(
            title="消息免打扰", control_type="CheckBox"
        )
        if mute_checkbox.get_toggle_state():
            if state == "open":
                print(f"群聊'{group_name}'的消息免打扰已开启,无需再开启消息免打扰!")
            if state == "close":
                mute_checkbox.click_input()
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

        else:
            if state == "open":
                mute_checkbox.click_input()
            if state == "close":
                print(f"群聊'{group_name}'的消息免打扰未开启,无需再关闭消息免打扰!")
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

    @staticmethod
    def sticky_group_on_top(
        group_name: str,
        state="open",
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来将微信群聊聊天置顶或取消聊天置顶\n
        Args:
            group_name:\t群聊名称\n
            state:\t取值为open或close,默认值为open,用来决定是否将该群聊聊天置顶,state为open时将该群聊聊天置顶,state为close时取消该群聊聊天置顶\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        sticky_on_top_checkbox = group_chat_settings_window.child_window(
            title="置顶聊天", control_type="CheckBox"
        )
        if not sticky_on_top_checkbox.get_toggle_state():
            if state == "open":
                sticky_on_top_checkbox.click_input()
            if state == "close":
                print(f"群聊'{group_name}'的置顶聊天未开启,无需再关闭置顶聊天!")
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
        else:
            if state == "open":
                print(f"群聊'{group_name}'的置顶聊天已开启,无需再设置为置顶聊天!")
            if state == "close":
                sticky_on_top_checkbox.click_input()
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

    @staticmethod
    def save_group_to_contacts(
        group_name: str,
        state: str = "open",
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来将群聊保存或取消保存到通讯录\n
        Args:
            group_name:\t群聊名称\n
            state:\t取值为open或close,默认值为open,用来,state为open时将该群聊保存至通讯录,state为close时取消该群保存到通讯录\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        choices = ["open", "close"]
        if state not in choices:
            raise WrongParameterError
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        save_to_contacts_checkbox = group_chat_settings_window.child_window(
            title="保存到通讯录", control_type="CheckBox"
        )
        if not save_to_contacts_checkbox.get_toggle_state():
            if state == "open":
                save_to_contacts_checkbox.click_input()
            if state == "close":
                print(f"群聊'{group_name}'未保存到通讯录,无需取消保存到通讯录！")
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
        else:
            if state == "open":
                print(f"群聊'{group_name}'已保存到通讯录,无需再保存到通讯录")
            if state == "close":
                save_to_contacts_checkbox.click_input()
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()

    @staticmethod
    def clear_group_chat_history(
        group_name: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来清空群聊聊天记录\n
        Args:
            group_name:群聊名称\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        clear_chat_history_button = group_chat_settings_window.child_window(
            **Buttons.ClearChatHistoryButton
        )
        clear_chat_history_button.click_input()
        confirm_button = main_window.child_window(
            **Buttons.ConfirmEmptyChatHistoryButon
        )
        confirm_button.click_input()
        if close_wechat:
            main_window.close()

    @staticmethod
    def quit_group_chat(
        group_name: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来退出微信群聊\n
        Args:
            group_name:\t群聊名称\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        quit_group_chat_button = group_chat_settings_window.child_window(
            **Buttons.QuitGroupButton
        )
        quit_group_chat_button.click_input()
        quit_button = main_window.child_window(**Buttons.ConfirmQuitGroupButton)
        quit_button.click_input()
        if close_wechat:
            main_window.close()

    @staticmethod
    def invite_others_to_group(
        group_name: str,
        friends: list[str],
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来邀请他人至群聊\n
        Args:
            group_name:\t群聊名称\n
            friends:\t所有待邀请好友备注列表\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        add = group_chat_settings_window.child_window(
            title="添加", control_type="ListItem", found_index=0
        )
        add.click_input()
        Add_member_window = main_window.child_window(**Main_window.AddMemberWindow)
        for member in friends:
            search = Add_member_window.child_window(title="搜索", control_type="Edit")
            search.click_input()
            Systemsettings.copy_text_to_windowsclipboard(member)
            pyautogui.hotkey("ctrl", "v")
            pyautogui.press("enter")
            pyautogui.press("backspace")
            # TODO 判断列表是否为空
            if len(friends) > 1:
                Tools.random_sleep()

        num = 0
        sel_mem = Add_member_window.child_window(
            title="选择联系人", control_type="Edit"
        )
        children = sel_mem.parent().children()
        print(len(children))
        if len(children) > 1:  # 判断是否在群
            str = children[1].window_text()
            res = re.search(r"\d+", str).group()
            num = int(res)
        if num != len(friends):
            cancel = Add_member_window.child_window(**Buttons.Cancel)
            cancel.click_input()
            return -1

        confirm = Add_member_window.child_window(**Buttons.CompleteButton)
        confirm.click_input()
        Tools.random_sleep(min=1, max=2)
        second_confirm_tips = Add_member_window.child_window(
            **Edits.inviteSecondConfirm
        )
        second = 0
        if second_confirm_tips.exists():
            second_confirm_cons = second_confirm_tips.parent().parent().children()
            second_confirm_btn = second_confirm_cons[2].children()[0]
            second_confirm_btn.click_input()
            Tools.random_sleep(min=1, max=2)
            second = 1
        group_chat_settings_window.close()
        if close_wechat:
            main_window.close()
        return second

    @staticmethod
    def remove_friend_from_group(
        group_name: str,
        friends: list[str],
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来将群成员移出群聊\n
        Args:
            group_name:\t群聊名称\n
            friends:\t所有移出群聊的成员备注列表\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        """
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        delete = group_chat_settings_window.child_window(
            title="", control_type="Button", found_index=2
        )
        if not delete.exists():
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
            raise NoPermissionError(
                f"你不是'{group_name}'的群主或管理员,无权将好友移出群聊"
            )
        else:
            delete.click_input()
            delete_member_window = main_window.child_window(
                **Main_window.DeleteMemberWindow
            )
            for member in friends:
                search = delete_member_window.child_window(
                    title="搜索", control_type="Edit"
                )
                search.click_input()
                Systemsettings.copy_text_to_windowsclipboard(member)
                pyautogui.hotkey("ctrl", "v")
                button = delete_member_window.child_window(
                    title=member, control_type="Button"
                )
                button.click_input()
            confirm = delete_member_window.child_window(**Buttons.CompleteButton)
            confirm.click_input()
            confirm_dialog_window = delete_member_window.child_window(
                class_name="ConfirmDialog", framework_id="Win32"
            )
            delete = confirm_dialog_window.child_window(**Buttons.DeleteButton)
            delete.click_input()
            group_chat_settings_window.close()
            if close_wechat:
                main_window.close()

    @staticmethod
    def edit_group_notice(
        group_name: str,
        content: str,
        search_pages: int = 5,
        wechat_path: str = None,
        is_maximize: bool = True,
        close_wechat: bool = True,
    ):
        """
        该方法用来编辑群公告\n
        Args:
            group_name:\t群聊名称\n
            content:\t群公告内容\n
            search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
            wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
                这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
                若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
            is_maximize:\t微信界面是否全屏,默认全屏。\n
            close_wechat\t:任务结束后是否关闭微信,默认关闭\n
        """
        desktop = Desktop(**Independent_window.Desktop)
        group_chat_settings_window, main_window = Tools.open_group_settings(
            group_name=group_name,
            wechat_path=wechat_path,
            is_maximize=is_maximize,
            search_pages=search_pages,
        )
        edit_group_notice_button = group_chat_settings_window.child_window(
            **Buttons.EditGroupNotificationButton
        )
        edit_group_notice_button.click_input()
        edit_group_notice_window = desktop.window(
            **Independent_window.GroupAnnouncementWindow
        )
        text = edit_group_notice_window.child_window(
            title="仅群主和管理员可编辑", control_type="Text"
        )
        if text.exists():
            edit_group_notice_window.close()
            group_chat_settings_window.close()
            main_window.click_input()
            if close_wechat:
                main_window.close()
            raise NoPermissionError(
                f"你不是'{group_name}'的群主或管理员,无权发布群公告"
            )
        else:
            edit_board = edit_group_notice_window.child_window(
                control_type="Edit", found_index=0
            )
            if edit_board.window_text() != "":
                edit_button = edit_group_notice_window.child_window(
                    **Buttons.EditButton
                )
                edit_button.click_input()
                time.sleep(1)
                pyautogui.hotkey("ctrl", "a")
                pyautogui.press("backspace")
                Systemsettings.copy_text_to_windowsclipboard(content)
                pyautogui.hotkey("ctrl", "v")
                confirm_button = edit_group_notice_window.child_window(
                    **Buttons.CompleteButton
                )
                confirm_button.click_input()
                confirm_pane = edit_group_notice_window.child_window(
                    title="", class_name="WeUIDialog", framework_id="Win32"
                )
                forward = confirm_pane.child_window(**Buttons.PublishButton)
                forward.click_input()
                time.sleep(2)
                main_window.click_input()
                if close_wechat:
                    main_window.close()
            else:
                edit_board.click_input()
                time.sleep(1)
                pyautogui.hotkey("ctrl", "a")
                pyautogui.press("backspace")
                Systemsettings.copy_text_to_windowsclipboard(content)
                pyautogui.hotkey("ctrl", "v")
                confirm_button = edit_group_notice_window.child_window(
                    **Buttons.CompleteButton
                )
                confirm_button.click_input()
                confirm_pane = edit_group_notice_window.child_window(
                    title="", class_name="WeUIDialog", framework_id="Win32"
                )
                forward = confirm_pane.child_window(**Buttons.PublishButton)
                forward.click_input()
                time.sleep(2)
                main_window.click_input()
                if close_wechat:
                    main_window.close()


def create_group_chat(
    friends: list[str],
    group_name: str = None,
    wechat_path: str = None,
    is_maximize: bool = True,
    messages: list = [str],
    close_wechat: bool = True,
):
    """
    该函数用来新建群聊\n
    Args:
        friends:\t新群聊的好友备注列表。\n
        wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
            这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
            若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
        is_maximize:\t微信界面是否全屏,默认全屏。\n
        close_wechat:\t任务结束后是否关闭微信,默认关闭\n
        messages:\t建群后是否发送消息,messages非空列表,在建群后会发送消息\n
    """
    if len(friends) <= 2:
        raise CantCreateGroupError
    main_window = Tools.open_wechat(wechat_path=wechat_path, is_maximize=is_maximize)
    cerate_group_chat_button = main_window.child_window(
        title="发起群聊", control_type="Button"
    )
    cerate_group_chat_button.click_input()
    Add_member_window = main_window.child_window(**Main_window.AddMemberWindow)
    for member in friends:
        search = Add_member_window.child_window(title="搜索", control_type="Edit")
        search.click_input()
        Systemsettings.copy_text_to_windowsclipboard(member)
        pyautogui.hotkey("ctrl", "v")
        pyautogui.press("enter")
        pyautogui.press("backspace")
        time.sleep(2)
    confirm = Add_member_window.child_window(**Buttons.CompleteButton)
    confirm.click_input()
    time.sleep(10)
    if messages:
        group_edit = main_window.child_window(**Main_window.CurrentChatWindow)
        for message in message:
            Systemsettings.copy_text_to_windowsclipboard(message)
            pyautogui.hotkey("ctrl", "v")
            pyautogui.hotkey("alt", "s", _pause=False)
    if group_name:
        chat_message = main_window.child_window(**Buttons.ChatMessageButton)
        chat_message.click_input()
        group_settings_window = main_window.child_window(
            **Main_window.GroupSettingsWindow
        )
        change_group_name_button = group_settings_window.child_window(
            **Buttons.ChangeGroupNameButton
        )
        change_group_name_button.click_input()
        pyautogui.hotkey("ctrl", "a")
        pyautogui.press("backspace")
        change_group_name_edit = group_settings_window.child_window(
            control_type="Edit", class_name="EditWnd", framework_id="Win32"
        )
        change_group_name_edit.click_input()
        Systemsettings.copy_text_to_windowsclipboard(group_name)
        pyautogui.hotkey("ctrl", "v")
        pyautogui.press("enter")
        group_settings_window.close()
    if close_wechat:
        main_window.close()


def change_group_name(
    group_name: str,
    change_name: str,
    search_pages: int = 5,
    wechat_path: str = None,
    is_maximize: bool = True,
    close_wechat: bool = True,
):
    """
    该函数用来修改群聊名称\n
    Args:
        group_name:群聊名称\n
        change_name:待修改的名称\n
        search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
        wechat_path:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
            这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
            若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
        is_maximize:微信界面是否全屏,默认全屏。\n
        close_wechat:任务结束后是否关闭微信,默认关闭\n
    """
    if group_name == change_name:
        raise SameNameError(f"待修改的群名需与先前的群名不同才可修改！")
    group_chat_settings_window, main_window = Tools.open_group_settings(
        group_name=group_name,
        wechat_path=wechat_path,
        is_maximize=is_maximize,
        search_pages=search_pages,
    )
    text = group_chat_settings_window.child_window(
        title="仅群主或管理员可以修改", control_type="Text"
    )
    if text.exists():
        group_chat_settings_window.close()
        main_window.click_input()
        if close_wechat:
            main_window.close()
        raise NoPermissionError(f"你不是'{group_name}'的群主或管理员,无权修改群聊名称")
    else:
        change_group_name_button = group_chat_settings_window.child_window(
            **Buttons.ChangeGroupNameButton
        )
        change_group_name_button.click_input()
        change_group_name_edit = group_chat_settings_window.child_window(
            control_type="Edit", class_name="EditWnd", framework_id="Win32"
        )
        change_group_name_edit.click_input()
        time.sleep(0.5)
        pyautogui.press("end")
        time.sleep(0.5)
        for _ in range(35):
            pyautogui.press("backspace")
        time.sleep(0.5)
        Systemsettings.copy_text_to_windowsclipboard(change_name)
        pyautogui.hotkey("ctrl", "v")
        pyautogui.press("enter")
        group_chat_settings_window.close()
        main_window.click_input()
        if close_wechat:
            main_window.close()


def invite_others_to_group(
    group_name: str,
    friends: list[str],
    search_pages: int = 5,
    wechat_path: str = None,
    is_maximize: bool = True,
    close_wechat: bool = True,
):
    """
    该函数用来邀请他人至群聊\n
    Args:
        group_name:\t群聊名称\n
        friends:\t所有待邀请好友备注列表\n
        search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
        wechat_path:微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
            这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
            若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
        is_maximize:\t微信界面是否全屏,默认全屏。\n
        close_wechat:\t任务结束后是否关闭微信,默认关闭\n
    """
    group_chat_settings_window, main_window = Tools.open_group_settings(
        group_name=group_name,
        wechat_path=wechat_path,
        is_maximize=is_maximize,
        search_pages=search_pages,
    )
    add = group_chat_settings_window.child_window(
        title="", control_type="Button", found_index=1
    )
    add.click_input()
    Add_member_window = main_window.child_window(**Main_window.AddMemberWindow)
    for member in friends:
        search = Add_member_window.child_window(title="搜索", control_type="Edit")
        search.click_input()
        Systemsettings.copy_text_to_windowsclipboard(member)
        pyautogui.hotkey("ctrl", "v")
        pyautogui.press("enter")
        pyautogui.press("backspace")
        time.sleep(2)
    confirm = Add_member_window.child_window(**Buttons.CompleteButton)
    confirm.click_input()
    group_chat_settings_window.close()
    if close_wechat:
        main_window.close()


def remove_friend_from_group(
    group_name: str,
    friends: list[str],
    search_pages: int = 5,
    wechat_path: str = None,
    is_maximize: bool = True,
    close_wechat: bool = True,
):
    """
    该函数用来将群成员移出群聊\n
    Args:
        group_name:\t群聊名称\n
        friends:\t所有移出群聊的成员备注列表\n
        search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
        wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
            这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
            若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
        is_maximize:\t微信界面是否全屏,默认全屏。\n
        close_wechat:\t任务结束后是否关闭微信,默认关闭\n
    """
    group_chat_settings_window, main_window = Tools.open_group_settings(
        group_name=group_name,
        wechat_path=wechat_path,
        is_maximize=is_maximize,
        search_pages=search_pages,
    )
    delete = group_chat_settings_window.child_window(
        title="", control_type="Button", found_index=2
    )
    if not delete.exists():
        group_chat_settings_window.close()
        main_window.click_input()
        if close_wechat:
            main_window.close()
        raise NoPermissionError(
            f"你不是'{group_name}'的群主或管理员,无权将好友移出群聊"
        )
    else:
        delete.click_input()
        delete_member_window = main_window.child_window(
            **Main_window.DeleteMemberWindow
        )
        for member in friends:
            search = delete_member_window.child_window(
                title="搜索", control_type="Edit"
            )
            search.click_input()
            Systemsettings.copy_text_to_windowsclipboard(member)
            pyautogui.hotkey("ctrl", "v")
            button = delete_member_window.child_window(
                title=member, control_type="Button"
            )
            button.click_input()
        confirm = delete_member_window.child_window(**Buttons.CompleteButton)
        confirm.click_input()
        confirm_dialog_window = delete_member_window.child_window(
            class_name="ConfirmDialog", framework_id="Win32"
        )
        delete = confirm_dialog_window.child_window(**Buttons.DeleteButton)
        delete.click_input()
        group_chat_settings_window.close()
        if close_wechat:
            main_window.close()


def edit_group_notice(
    group_name: str,
    content: str,
    search_pages: int = 5,
    wechat_path: str = None,
    is_maximize: bool = True,
    close_wechat: bool = True,
):
    """
    该函数用来编辑群公告\n
    Args:
        group_name:\t群聊名称\n
        content:\t群公告内容\n
        search_pages:\t在会话列表中查询查找好友时滚动列表的次数,默认为10,一次可查询5-12人,当search_pages为0时,直接从顶部搜索栏搜索好友信息打开聊天界面\n
        wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
        这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
        若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
        is_maximize:\t微信界面是否全屏,默认全屏。\n
        close_wechat\t:任务结束后是否关闭微信,默认关闭\n
    """
    desktop = Desktop(**Independent_window.Desktop)
    group_chat_settings_window, main_window = Tools.open_group_settings(
        group_name=group_name,
        wechat_path=wechat_path,
        is_maximize=is_maximize,
        search_pages=search_pages,
    )
    edit_group_notice_button = group_chat_settings_window.child_window(
        **Buttons.EditGroupNotificationButton
    )
    edit_group_notice_button.click_input()
    edit_group_notice_window = desktop.window(
        **Independent_window.GroupAnnouncementWindow
    )
    text = edit_group_notice_window.child_window(
        title="仅群主和管理员可编辑", control_type="Text"
    )
    if text.exists():
        edit_group_notice_window.close()
        group_chat_settings_window.close()
        main_window.click_input()
        if close_wechat:
            main_window.close()
        raise NoPermissionError(f"你不是'{group_name}'的群主或管理员,无权发布群公告")
    else:
        edit_board = edit_group_notice_window.child_window(
            control_type="Edit", found_index=0
        )
        if edit_board.window_text() != "":
            edit_button = edit_group_notice_window.child_window(**Buttons.EditButton)
            edit_button.click_input()
            time.sleep(1)
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            Systemsettings.copy_text_to_windowsclipboard(content)
            pyautogui.hotkey("ctrl", "v")
            confirm_button = edit_group_notice_window.child_window(
                **Buttons.CompleteButton
            )
            confirm_button.click_input()
            confirm_pane = edit_group_notice_window.child_window(
                title="", class_name="WeUIDialog", framework_id="Win32"
            )
            forward = confirm_pane.child_window(**Buttons.PublishButton)
            forward.click_input()
            time.sleep(2)
            main_window.click_input()
            if close_wechat:
                main_window.close()
        else:
            edit_board.click_input()
            time.sleep(1)
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            Systemsettings.copy_text_to_windowsclipboard(content)
            pyautogui.hotkey("ctrl", "v")
            confirm_button = edit_group_notice_window.child_window(
                **Buttons.CompleteButton
            )
            confirm_button.click_input()
            confirm_pane = edit_group_notice_window.child_window(
                title="", class_name="WeUIDialog", framework_id="Win32"
            )
            forward = confirm_pane.child_window(**Buttons.PublishButton)
            forward.click_input()
            time.sleep(2)
            main_window.click_input()
            if close_wechat:
                main_window.close()


def get_groups_info(
    wechat_path: str = None, is_maximize: bool = True, close_wechat: bool = True
):
    """
    该函数用来获取通讯录中所有群聊的信息(名称,成员数量)\n
    结果以json格式返回\n
    Args:
        wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。\n
            这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
            若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
        is_maximize:\t微信界面是否全屏,默认全屏。\n
        close_wechat:\t任务结束后是否关闭微信,默认关闭\n
    """

    def remove_duplicate(List1, List2):
        # 为了保证两个列表使用extend方法合二为一后没有重复项
        # 利用集合的intersection运算找到两个列表的公共部分并将其在其中一个列表中去除掉
        ##a=[1,2,3,4],b=[3,4,5,6],最后返回值为a=[1,2,3,4],b=[5,6]
        common = set(List1).intersection(set(List2))
        List2 = [element for element in List2 if element not in common]
        return List1, List2

    def get_info(group_chat_list):
        names = [
            chat.children()[0]
            .children()[0]
            .children(control_type="Button")[0]
            .texts()[0]
            for chat in group_chat_list
        ]
        numbers = [
            chat.children()[0]
            .children()[0]
            .children()[1]
            .children()[0]
            .children()[1]
            .texts()[0]
            for chat in group_chat_list
        ]
        numbers = [number.replace("(", "").replace(")", "") for number in numbers]
        return names, numbers

    contacts_settings_window = Tools.open_contacts_settings(
        wechat_path=wechat_path, is_maximize=is_maximize, close_wechat=close_wechat
    )[0]
    recent_group_chat = contacts_settings_window.child_window(
        control_type="Button", title="最近群聊"
    )
    try:
        group_chat_list_item = contacts_settings_window.child_window(
            control_type="List", found_index=0, title=""
        ).children(control_type="ListItem", title="")
        first_group = (
            group_chat_list_item[0]
            .children()[0]
            .children()[0]
            .children(control_type="Button")[0]
        )
        first_group.click_input()
    except IndexError:
        recent_group_chat.set_focus()
        recent_group_chat.click_input()
        group_chat_list_item = contacts_settings_window.child_window(
            control_type="List", found_index=0, title=""
        ).children(control_type="ListItem", title="")
        first_group = (
            group_chat_list_item[0]
            .children()[0]
            .children()[0]
            .children(control_type="Button")[0]
        )
        first_group.click_input()
    pyautogui.press("End")
    group_chat_list_item = contacts_settings_window.child_window(
        control_type="List", found_index=0, title=""
    ).children(control_type="ListItem", title="")
    last_group_name = get_info(group_chat_list_item)[0][-1]
    pyautogui.press("Home")
    temp = [
        last_group_name,
        "nothing",
    ]  # 记录最后一个群的群聊名称，和get_friends_info一样的思路
    groups_members = []
    groups_names = []
    record1 = []
    record2 = []
    while (
        temp[-1] != temp[0]
    ):  # 比较temp中记录的群聊名称有没有和temp首个元素相同，若相同说明已经到达底部，结束循环
        group_chat_list_item = contacts_settings_window.child_window(
            control_type="List", found_index=0, title=""
        ).children(control_type="ListItem", title="")
        names, numbers = get_info(group_chat_list_item)
        temp.append(names[-1])
        record1.append(names)
        record2.append(numbers)
        pyautogui.press("pagedown", _pause=False)
    contacts_settings_window.close()
    temp.clear()
    record1[-1], record1[-2] = remove_duplicate(record1[-1], record1[-2])
    record2[-1], record2[-2] = remove_duplicate(record2[-1], record2[-2])
    for names in record1:
        groups_names.extend(names)
    for numbers in record2:
        groups_members.extend(numbers)
    record = zip(groups_names, groups_members)
    groups_info = [{"群聊名称": group[0], "群聊人数": group[1]} for group in record]
    groups_info_json = json.dumps(groups_info, indent=4, ensure_ascii=False)
    return groups_info_json


def check_new_message(
    duration: str = None, wechat_path: str = None, close_wechat: bool = True
):
    """
    该函数用来查看新消息,若你传入了duration参数,那么可以用来监听新消息\n
    注意,使用该功能需要开启文件传输助手功能,为了更好监听新消息.需要切换聊天界面至文件传输助手\n
    否则当前聊天界面内的新消息无法监控\n
    当你传入duration后如出现偶尔停顿此为正常等待机制:每遍历一次会话列表会停顿一小段时间等待新消息\n
    Args:
        duration:\t监听消息持续时长,格式:'s','min','h'单位:s/秒,min/分,h/小时\n
        wechat_path:\t微信的WeChat.exe文件地址,当微信未登录时,该函数使用此地址启动微信并点击登录完成打开微信界面。
            这里强烈建议将微信路径加入到windows环境变量中,因为该函数默认使用windows环境变量中的Wechat.exe路径启动微信,此时调用该函数无需传入该参数
            若你没有设置微信的Wechat.exe地址为环境变量,那么你需要传入该文件地址作为参数否则会引发错误无法打开微信！
        is_maximize:\t微信界面是否全屏,默认全屏。\n
        close_wechat:\t任务结束后是否关闭微信,默认关闭\n
    Returns:
        新消息json or 未查找到任何新消息\n
        json格式:[{'名称':'好友备注','新消息条数',\d+:'类型':'群聊or个人or公众号','消息':[str]}]\n
    """
    Names = []  # 有新消息的好友名称
    Nums = []  # 与Names中好友一一对应的消息条数
    search_pages = 1  # 在聊天列表中查找好友的页数

    # 先遍历消息列表查找是否存在新消息,然后在遍历一遍消息列表,点击具有新消息的好友，记录消息，没有直接返回'未查找到任何新消息'
    def get_message_content(name, number, search_pages):
        Messages = []
        main_window = Tools.find_friend_in_MessageList(
            friend=name, search_pages=search_pages
        )[1]
        check_more_messages_button = main_window.child_window(
            **Buttons.CheckMoreMessagesButton
        )
        voice_call_button = main_window.child_window(
            **Buttons.VoiceCallButton
        )  # 语音聊天按钮
        video_call_button = main_window.child_window(
            **Buttons.VideoCallButton
        )  # 视频聊天按钮
        if (
            voice_call_button.exists() and not video_call_button.exists()
        ):  # 只有语音和聊天按钮没有视频聊天按钮是群聊
            type = "群聊"
            chatList = main_window.child_window(**Main_window.FriendChatList)
            messages = chatList.children(control_type="ListItem")
            Messages.extend(
                [
                    message
                    for message in messages
                    if not re.findall(r"\d\d:\d\d", message.window_text())
                ]
            )
            main_window.click_input()
            while len(list(set(Messages))) < number:
                if check_more_messages_button.exists():
                    check_more_messages_button.click_input()
                    main_window.click_input()
                pyautogui.press("pageup", _pause=False)
                messages = chatList.children(control_type="ListItem")
                Messages.extend(
                    [
                        message
                        for message in messages
                        if not re.findall(r"\d\d:\d\d", message.window_text())
                    ]
                )
            Messages = [message.window_text() for message in Messages]
            Messages = Messages[-number:]
            pyautogui.press("End")
            return {"名称": name, "新消息条数": number, "类型": type, "消息": Messages}
        if (
            video_call_button.exists() and video_call_button.exists()
        ):  # 同时有语音聊天和视频聊天按钮的是个人
            type = "好友"
            chatList = main_window.child_window(**Main_window.FriendChatList)
            messages = chatList.children(control_type="ListItem")
            Messages.extend(
                [
                    message
                    for message in messages
                    if not re.findall(r"\d\d:\d\d", message.window_text())
                ]
            )
            main_window.click_input()
            while len(list(set(Messages))) < number:
                if (
                    check_more_messages_button.exists()
                ):  # 滑动到顶部出现查看新消息标识的按钮,点击后继续向上。
                    check_more_messages_button.click_input()
                    main_window.click_input()
                pyautogui.press("pageup", _pause=False)
                messages = chatList.children(control_type="ListItem")
                Messages.extend(
                    [
                        message
                        for message in messages
                        if not re.findall(r"\d\d:\d\d", message.window_text())
                    ]
                )
            Messages = [message.window_text() for message in Messages]
            Messages = Messages[-number:]  # 从后往前倒数number条消息
            pyautogui.press("End")
            return {"名称": name, "新消息条数": number, "类型": type, "消息": Messages}
        else:  # 都没有是公众号
            type = "公众号"
            return {"名称": name, "新消息条数": number, "类型": type}

    def record():
        # 遍历当前会话列表内的所有成员，获取他们的名称和新消息条数，没有新消息的话返回[],[]
        # newMessagefriends为会话列表(List)中所有含有新消息的ListItem
        newMessagefriends = [
            friend
            for friend in messageList.items()
            if "条新消息" in friend.window_text()
        ]
        if newMessagefriends:
            # newMessageTips为newMessagefriends中每个元素的文本:['测试365 5条新消息','一家人已置顶20条新消息']这样的字符串列表
            newMessageTips = [friend.window_text() for friend in newMessagefriends]
            # 会话列表中的好友具有Text属性，Text内容为备注名，通过这个按钮的名称获取好友名字
            names = [
                friend.descendants(control_type="Text")[0].window_text()
                for friend in newMessagefriends
            ]
            # 此时filtered_Tips变为：['5条新消息','20条新消息']直接正则匹配就不会出问题了
            filtered_Tips = [
                friend.replace(name, "") for name, friend in zip(names, newMessageTips)
            ]
            nums = [int(re.findall(r"\d+", tip)[0]) for tip in filtered_Tips]
            return names, nums
        return [], []

    # 打开文件传输助手是为了防止当前窗口有好友给自己发消息无法检测到,因为当前窗口即使有新消息也不会在会话列表中好友头像上显示数字,
    main_window = Tools.open_dialog_window(
        friend="文件传输助手", wechat_path=wechat_path, is_maximize=True
    )[1]

    original = sys.stdout
    sys.stdout = open("wxdebug.txt", "w", encoding="utf-8")
    main_window.print_control_identifiers()
    sys.stdout.close()
    sys.stdout = original

    messageList = main_window.child_window(**Main_window.MessageList)
    total_num = len(messageList.children())
    if not duration:  # 没有持续时间,直接遍历一遍结束。
        if (
            total_num <= 12
        ):  # 聊天列表不足12人以上,会话列表没有满,没有滑块，不用遍历,直接原地等待即可
            names, nums = record()
            if names and nums:
                Names.extend(names)
                Nums.extend(nums)
            dic = dict(zip(Names, Nums))  # 临时变量,存储好友名称与新消息数量的字典
            if dic:
                newMessages = []
                for key, value in dic.items():
                    newMessages.append(
                        get_message_content(key, value, search_pages=search_pages)
                    )
                Tools.open_dialog_window(
                    friend="文件传输助手", wechat_path=wechat_path, is_maximize=True
                )
                if close_wechat:
                    main_window.close()
                newMessages_json = json.dumps(newMessages, ensure_ascii=False, indent=4)
                return newMessages_json
            if close_wechat:
                main_window.close()
            return "未查找到新消息"
        else:
            x, y = messageList.rectangle().right - 5, messageList.rectangle().top + 8
            mouse.click(coords=(x, y))  # 点击右上方激活滑块
            pyautogui.press("Home")
            pyautogui.press("End")
            lastmemberName = messageList.items()[-1].window_text()
            pyautogui.press("Home")  # 按下Home健确保从顶部开始
            while messageList.items()[-1].window_text() != lastmemberName:
                names, nums = record()
                if names and nums:
                    Names.extend(names)
                    Nums.extend(nums)
                pyautogui.keyDown("pagedown", _pause=False)
                search_pages += 1
            pyautogui.press("Home")
            #################
            # 回到顶部后,再查找一下,以防在向下遍历会话列表时顶部有好友给发消息,没检测到
            names, nums = record()
            if names and nums:
                Names.extend(names)
                Nums.extend(nums)
            ###########################
            dic = dict(zip(Names, Nums))  # 临时变量,存储好友名称与新消息数量的字典
            if dic:
                newMessages = []
                for key, value in dic.items():
                    newMessages.append(
                        get_message_content(key, value, search_pages=search_pages)
                    )
                Tools.open_dialog_window(
                    friend="文件传输助手", wechat_path=wechat_path, is_maximize=True
                )
                if close_wechat:
                    main_window.close()
                newMessages_json = json.dumps(newMessages, ensure_ascii=False, indent=4)
                return newMessages_json
            if close_wechat:
                main_window.close()
            return "未查找到新消息"
    else:  # 有持续时间,需要在指定时间内一直遍历,最终返回结果
        if (
            total_num <= 12
        ):  # 聊天列表不足12人以上,会话列表没有满,没有滑块，不用遍历,直接原地等待即可
            duration = match_duration(duration)
            if not duration:
                main_window.close()
                raise TimeNotCorrectError
            start_time = time.time()
            while time.time() - start_time <= duration:
                names, nums = record()
                if names and nums:
                    Names.extend(names)
                    Nums.extend(nums)
            dic = dict(zip(Names, Nums))  # 临时变量,存储好友名称与新消息数量的字典
            if dic:
                newMessages = []
                for key, value in dic.items():
                    newMessages.append(
                        get_message_content(key, value, search_pages=search_pages)
                    )
                Tools.open_dialog_window(
                    friend="文件传输助手", wechat_path=wechat_path, is_maximize=True
                )
                if close_wechat:
                    main_window.close()
                newMessages_json = json.dumps(newMessages, ensure_ascii=False, indent=4)
                return newMessages_json
            if close_wechat:
                main_window.close()
            return "未查找到新消息"
        else:
            x, y = messageList.rectangle().right - 5, messageList.rectangle().top + 8
            mouse.click(coords=(x, y))  # 点击右上方激活滑块
            pyautogui.press("Home")
            pyautogui.press("End")
            lastmemberName = messageList.items()[-1].window_text()
            pyautogui.press("Home")  # 按下Home健确保从顶部开始
            if "s" in duration:  # 每遍历完一次消息列表停一会儿
                wait_time = 1  # n秒的话每遍历一次停留1s
            if "min" in duration:
                wait_time = 5  # n分钟的话每遍历一次停留5s
            if "h" in duration:
                wait_time = 20  # n小时的话每遍历一次停留20s
            duration = match_duration(duration)
            if not duration:
                main_window.close()
                raise TimeNotCorrectError
            start_time = time.time()
            while time.time() - start_time <= duration:
                while messageList.items()[-1].window_text() != lastmemberName:
                    names, nums = record()
                    if names and nums:
                        Names.extend(names)
                        Nums.extend(nums)
                    pyautogui.press("pagedown", _pause=False)
                    search_pages += 1
                pyautogui.press("Home")
                time.sleep(wait_time)
            #################
            # 回到顶部后,再查找一下顶部,以防在向下遍历会话列表时顶部有好友给发消息,没检测到
            names, nums = record()
            if names and nums:
                Names.extend(names)
                Nums.extend(nums)
            #################
            dic = dict(zip(Names, Nums))  # 临时变量,存储好友名称与新消息数量的字典
            if dic:
                newMessages = []
                for key, value in dic.items():
                    newMessages.append(
                        get_message_content(key, value, search_pages=search_pages)
                    )
                Tools.open_dialog_window(
                    friend="文件传输助手", wechat_path=wechat_path, is_maximize=True
                )
                if close_wechat:
                    main_window.close()
                newMessages_json = json.dumps(newMessages, ensure_ascii=False, indent=4)
                return newMessages_json
            if close_wechat:
                main_window.close()
            return "未查找到新消息"
