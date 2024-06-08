## 基于wxhelper

<br>

### 1.启动recv/tcpserver
#### 监听config.ini中Recv下面指定端口用于wxhelper钩子调用
#### 按照该监听端口收到消息记录入数据库
```
[Recv]
port=19099
```
### 2.启动handle/index处理1中收到的消息
#### 根据1监听端口处理消息

<br>

### (多开)流程
#### 1.修改config，wxhelper端口
#### 2.管理员身份单个启动微信
#### 3.启动wamp，数据库
#### 4.管理员身份启动命令行
```
// 多开
ConsoleInject.exe -I 18028 -p C:\Users\admin\Desktop\wxhelper-3.9.2.23-v9\tool\injector\wxhelper.dll -m 18028
// 单开
Injector.exe --process-name notepad.exe --inject C:\Temp\myHooks.dll
```
#### 5.调用接口1获取微信信息记录数据库account表中端口
#### 6.调用接口9启动钩子




TODO 解析群指令按不同微信账号获取