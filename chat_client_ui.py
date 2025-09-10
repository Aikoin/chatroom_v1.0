#!/usr/bin/env python3
import asyncio, sys, datetime
from prompt_toolkit.application import Application
from prompt_toolkit.layout import Layout, HSplit
from prompt_toolkit.widgets import TextArea
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.patch_stdout import patch_stdout

class ChatClient:
    def __init__(self, reader, writer, username):
        self.reader = reader
        self.writer = writer
        self.username = username
        self.messages = TextArea(style="class:output", scrollbar=True, wrap_lines=True, focusable=False)
        self.input_field = TextArea(height=1, prompt='> ', multiline=False)
        self.layout = Layout(HSplit([self.messages, self.input_field]))
        self.kb = KeyBindings()
        self.kb.add('enter')(self.send_message)
        self.app = Application(layout=self.layout, key_bindings=self.kb, full_screen=True)
        self.running = True

    def add_message(self, text):
        self.messages.text += text + '\n'
        self.messages.buffer.cursor_down()
    
    def send_message(self, event):
        msg = self.input_field.text.strip()
        if not msg:
            return
        if msg == '/q':
            self.writer.write(f'/quit_internal_signal\n'.encode())
            asyncio.create_task(self.writer.drain())
            self.running = False
            event.app.exit()
            return
        if msg == '/c':
            self.writer.write(f'/count_internal_signal\n'.encode())
            asyncio.create_task(self.writer.drain())
            self.input_field.text = ''
            return
        ts = datetime.datetime.now().strftime('%H:%M:%S')
        line = f'[{ts}] {self.username}: {msg}\n'
        self.writer.write(line.encode())
        asyncio.create_task(self.writer.drain())
        self.input_field.text = ''

    async def receive_loop(self):
        while self.running:
            data = await self.reader.readline()
            if not data:
                break
            text = data.decode().rstrip()
            if text.startswith('/count_result_internal_signal '):
                num = text.split(' ', 1)[1]
                self.add_message(f'👥 当前在线人数: {num}')
                continue
            self.add_message(text)

    async def run(self):
        # 进入聊天室，发送进入信号
        self.writer.write(f'/enter_internal_signal {self.username}\n'.encode())
        await self.writer.drain()
        with patch_stdout():
            await asyncio.gather(self.receive_loop(), self.app.run_async())

async def main(ip, port, username):
    reader, writer = await asyncio.open_connection(ip, port)
    client = ChatClient(reader, writer, username)
    await client.run()

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("用法: python3 chat_client_ui.py <IP> <端口> <用户名>")
        sys.exit(1)
    ip, port = sys.argv[1], int(sys.argv[2])
    username = sys.argv[3] if len(sys.argv) > 3 else f"用户{datetime.datetime.now().strftime('%H%M%S')}"
    asyncio.run(main(ip, port, username))
