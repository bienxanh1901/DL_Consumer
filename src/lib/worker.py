"""Worker"""
import json

from lib.connectors.influx import InfluxDBConnector
from lib.connectors.kafka import KafkaConnector
from lib.message import Message
from lib.logger import LoggerMixin


class Worker(LoggerMixin):
    """
    Worker
    """
    def __init__(self) -> None:
        super().__init__()

        self.influx = InfluxDBConnector()
        self.kafka = KafkaConnector()
        self.message = Message()

    async def process_single_message(self, key: str, data: dict) -> bool:
        """
        Process the kafka data
        """
        result = True
        if await self.message.parse(key, data):
            result = await self.write_influx()
        return result

    async def write_influx(self) -> bool:
        """Write data to influxdb"""
        record = self.message.influxdb_record()
        self.log.info("write %s", json.dumps(record))
        return await self.influx.write(record)
        # return True
    
    async def run(self) -> None:
        """
        Run the worker
        """
        self.log.info('event=start-worker')
        async for msg in self.kafka.get_message():
            if not await self.process_single_message(msg.key, msg.value):
                break