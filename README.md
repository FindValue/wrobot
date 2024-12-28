## 基于wxhelper逻辑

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

## 启动流程（管理员身份）
## 1.运行单个微信(客户端)
## 2.运行run.py脚本