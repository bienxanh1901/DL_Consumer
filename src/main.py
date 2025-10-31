import os
import asyncio

from lib.worker import Worker

async def main():
    """Main function"""
    worker = Worker()
    await worker.run()

if __name__ == "__main__":
    asyncio.run(main())
