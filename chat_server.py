#!/usr/bin/env python3
import asyncio, sys, datetime

clients = {}  # writer -> username

async def handle(reader, writer):
    clients[writer] = None
    try:
        while True:
            data = await reader.readline()
            if not data:
                break
            text = data.decode().rstrip()

            # 进入聊天室信号
            if text.startswith('/enter_internal_signal '):
                username = text.split(' ', 1)[1]
                clients[writer] = username
                ts = datetime.datetime.now().strftime('%H:%M:%S')
                msg = f'🪼【{username}】已进入聊天室\n'
                dead = []
                for w in clients.keys():
                    try:
                        w.write(msg.encode())
                        await w.drain()
                    except:
                        dead.append(w)
                for w in dead:
                    clients.pop(w, None)
                continue

            # 退出聊天室信号
            if text == '/quit_internal_signal':
                username = clients.get(writer, "未知用户")
                ts = datetime.datetime.now().strftime('%H:%M:%S')
                msg = f'💨【{username}】已退出聊天室\n'
                dead = []
                for w in clients.keys():
                    try:
                        w.write(msg.encode())
                        await w.drain()
                    except:
                        dead.append(w)
                for w in dead:
                    clients.pop(w, None)
                break

            # 查询人数信号
            if text == '/count_internal_signal':
                count = len([u for u in clients.values() if u])
                reply = f'/count_result_internal_signal {count}\n'
                writer.write(reply.encode())
                await writer.drain()
                continue

            # 普通消息
            dead = []
            for w in clients.keys():
                try:
                    w.write(data)
                    await w.drain()
                except:
                    dead.append(w)
            for w in dead:
                clients.pop(w, None)
    finally:
        clients.pop(writer, None)
        try:
            writer.close()
            await writer.wait_closed()
        except:
            pass

async def main(port: int):
    server = await asyncio.start_server(handle, '0.0.0.0', port)
    async with server:
        await server.serve_forever()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 12345
    asyncio.run(main(port))
