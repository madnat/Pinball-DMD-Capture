import os

import uvicorn

from .receiver_queue import MeasuredWebSocket
from .wire import MAX_RECORD

if __name__ == "__main__":
    uvicorn.run(
        "pinball_connect.main:app",
        host=os.getenv("PINBALL_CONNECT_HOST", "127.0.0.1"),
        port=int(os.getenv("PINBALL_CONNECT_PORT", "8000")),
        ws=MeasuredWebSocket,
        ws_max_size=MAX_RECORD,
        ws_per_message_deflate=False,
        workers=1,
    )
