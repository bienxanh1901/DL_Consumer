"""Message Parser"""
from datetime import datetime
from enum import StrEnum, auto
import json

from lib.logger import LoggerMixin

class MessageCode(StrEnum):
    DeviceLoginMessage = "DeviceLoginMessage",
    DataUploadMessage = "DataUploadMessage",
    BackupDataUploadMessage = "BackupDataUploadMessage",
    ImageUploadMessage = "ImageUploadMessage",
    AlertUploadMessage = "AlertUploadMessage",
    UnknownMessage = "UnknownMessage"
class Message(LoggerMixin):
    """
    Message
    """
    def __init__(self) -> None:
        super().__init__()
        self.code = MessageCode.UnknownMessage
        self.imei = ""
        self.data = {}
        self.time = 0
        self.measurement = ""
        self.valid = False

    def clear(self) -> None:
        """
        Clear the object before parsing
        """
        self.code = MessageCode.UnknownMessage
        self.imei = ""
        self.data = {}
        self.time = 0
        self.measurement = ""
        self.valid = False

    def influxdb_record(self) -> dict:
        result = {}
        if self.valid:
            result = {
                'measurement': self.measurement,
                'tags': {
                    'device_id': self.imei
                },
                'fields': self.data,
                'time': int(self.time)
            }

        return result
    
    async def parse(self, key: str, data: dict) -> bool:
        """
        Parse the message
        return: True if data valid, False otherwise
        """
        self.clear()

        if not key:
            return False
        
        header = self.event = data.get("header", {})
        body = self.event = data.get("body", {})
        if not header or not body:
            return False

        self.imei = key
        self.code = header.get("message_code", "")
        if self.code == MessageCode.DataUploadMessage or self.code == MessageCode.BackupDataUploadMessage:
            self.data = {
                "rfid": body["rfid"],
                "licensePlate": body["licensePlate"],
                "weight": body["weight"]
            }
            self.measurement = "weight_data"
        elif self.code == MessageCode.AlertUploadMessage:
            self.data = {
                "alert": json.dumps(body["alert"]),
            }
            self.measurement = "alert_data"
            return False

        self.time = body["timestamp"]
        # time = datetime.fromtimestamp(self.time,)
        # self.log.info("time=%s", time.strftime("%d-%m-%y %H:%M:%S"))
        self.valid = True
        return True

