"""Kafka Connector"""
import os
import json

from kafka import KafkaConsumer
from lib.logger import LoggerMixin


def str2dict(data: str) -> dict:
    """
    Parse message data to dictionary
    """
    data_dict = {}

    if data:
        try:
            data_dict = json.loads(data)
        except:
            pass

    return data_dict

class KafkaConnector(LoggerMixin):
    """
    Kafka Connector
    """
    def __init__(self) -> None:
        super().__init__()

        bootstrap_servers = os.environ.get('KAFKA_HOST')
        username = os.environ.get('KAFKA_USERNAME')
        password = os.environ.get('KAFKA_PASSWORD')
        security_protocol = 'SASL_PLAINTEXT'
        sasl_mechanism = 'PLAIN'
        auto_offset_reset = 'earliest'
        group_id = os.environ.get("KAFKA_GROUP_ID")
        topic = os.environ.get("KAFKA_TOPIC")

        self.consumer =  KafkaConsumer(
            topic, 
            bootstrap_servers=bootstrap_servers,
            sasl_plain_username=username, 
            sasl_plain_password=password,
            security_protocol=security_protocol,
            sasl_mechanism=sasl_mechanism,
            auto_offset_reset=auto_offset_reset,
            group_id=group_id,
            value_deserializer=lambda m: str2dict(m.decode('utf-8')),
            key_deserializer=lambda m: m.decode('utf-8')
        )
    
    async def get_message(self):
        for message in self.consumer:
            if isinstance(message.value, dict):
                yield message
            else:
                self.log.warning('event=receive none json message')
            self.consumer.commit()