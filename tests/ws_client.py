import asyncio
import json
import time
import websockets

from argparse import ArgumentParser


async def execute(
    message: str,
    user_id: str,
    schema: str,
    host: str,
    port: int,
):
    async with websockets.connect(
        f"{schema}://{host}:{port}/api/v1/users/{user_id}/ws"
    ) as websocket:
        await websocket.send(
            json.dumps(
                {"message": message},
                ensure_ascii=False,
            )
        )
        try:
            while True:
                response = await websocket.recv()
                response = json.loads(response)
                print("Received:", response)
                tool_name = response.get("message", None)
                if tool_name == "pong":
                    time.sleep(5)
                    await websocket.send(
                        json.dumps(
                            {"message": "ping"},
                            ensure_ascii=False,
                        )
                    )
                elif tool_name == "ask_human_for_help":
                    msg = input(response["parameters"]["query"])
                    if msg is None:
                        status = "failure"
                    else:
                        status = "success"
                    send_text = json.dumps(
                        {"status": status, "message": {"input": msg}},
                        ensure_ascii=False,
                    )
                    print("send_text: ", send_text)
                    await websocket.send(send_text)
                else:
                    if "name" in response:
                        message = f"Tool: {response['name']}, Parameters: {response['parameters']}"
                        await websocket.send('{"status": "success", "message": {}}')
                    else:
                        message = response["message"]
        except websockets.exceptions.ConnectionClosed:
            print("Connection closed")


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--message", type=str, default="ping", help="query task")
    parser.add_argument("--schema", type=str, default="ws", help="url shema")
    parser.add_argument("--host", type=str, default="localhost", help="server host")
    parser.add_argument("--port", type=int, default=5000, help="server port")
    parser.add_argument("--user_id", type=str, default="1", help="user id")
    args = parser.parse_args()
    asyncio.run(
        execute(
            message=args.message,
            user_id=args.user_id,
            schema=args.schema,
            host=args.host,
            port=args.port,
        )
    )
