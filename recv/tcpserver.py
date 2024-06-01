import json
import threading
import socketserver
import pymysql

# 数据库操作
db = pymysql.connect(host="localhost", user="root", passwd="", port=3306, db="liverss")
cursor = db.cursor()


class ReceiveMsgSocketServer(socketserver.BaseRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def handle(self):
        conn = self.request
        while True:
            try:
                ptr_data = b""
                while True:
                    data = conn.recv(1024)
                    ptr_data += data
                    if len(data) == 0 or data[-1] == 0xA:
                        break

                msg = json.loads(ptr_data)
                # 收到消息插入数据库
                content = str(ptr_data, encoding="utf-8")
                try:
                    db.ping(reconnect=True)
                    cursor.execute(
                        "insert into wrobot(type, content, process) values(%s, %s, 0)",
                        (msg["type"], content),
                    )
                except Exception as e:
                    print("插入数据库错误:", e, content)
                ReceiveMsgSocketServer.msg_callback(msg)

            except OSError:
                break
            except json.JSONDecodeError:
                pass
            conn.sendall("200 OK".encode())
        conn.close()

    @staticmethod
    def msg_callback(msg):
        print(msg, "\n")


def start_socket_server(
    port: int = 19099, request_handler=ReceiveMsgSocketServer, main_thread: bool = True
) -> int or None:
    ip_port = ("127.0.0.1", port)
    print("开始监听", "\n")
    try:
        s = socketserver.ThreadingTCPServer(ip_port, request_handler)
        if main_thread:
            s.serve_forever()
        else:
            socket_server = threading.Thread(target=s.serve_forever)
            socket_server.setDaemon(True)
            socket_server.start()
            return socket_server.ident
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(e)
    return None


if __name__ == "__main__":
    start_socket_server()
