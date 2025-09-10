#!/bin/bash

echo "============================="
echo " Chatroom v1.0 by Aikoin 👾"
echo "============================="

echo "请选择模式:"
echo "1) 启动服务器"
echo "2) 启动客户端"
read -p "输入 1 或 2: " mode

DEFAULT_PORT=12345
DEFAULT_IP="127.0.0.1"

if [ "$mode" = "1" ]; then
    # 获取本机局域网 IP（适配 macOS）
    local_ip=$(ifconfig | awk '/inet / && $2 != "127.0.0.1" {print $2; exit}')
    echo "启动服务器，端口 $DEFAULT_PORT ..."
    echo "你的局域网IP是: $local_ip"
    echo "客户端可通过: $local_ip:$DEFAULT_PORT 连接"
    python3 chat_server.py $DEFAULT_PORT
elif [ "$mode" = "2" ]; then
    read -p "输入用户名 (留空使用随机用户名): " username
    if [ -z "$username" ]; then
        username="用户$RANDOM"
    fi
    read -p "输入服务器IP (默认 $DEFAULT_IP): " ip
    if [ -z "$ip" ]; then
        ip=$DEFAULT_IP
    fi
    echo "连接到 $ip:$DEFAULT_PORT ..."
    python3 chat_client_ui.py $ip $DEFAULT_PORT $username
else
    echo "无效输入"
    exit 1
fi
