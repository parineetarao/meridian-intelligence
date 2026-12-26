import asyncio
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from graph.nodes.gdelt_monitor import gdelt_monitor_node

class MockQueue:
    async def put(self, event):
        print(f"[QUEUE EVENT] {event.type} for {event.agent} - msg: {event.message} - payload: {event.payload}")

async def main():
    state = {'country_a': 'USA', 'country_b': 'RUSSIA', 'websocket_queue': MockQueue()}
    res = await gdelt_monitor_node(state)
    print("DONE")

asyncio.run(main())
