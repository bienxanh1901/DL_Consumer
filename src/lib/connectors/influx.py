"""InfluxDB connector"""
import json
import os
from datetime import datetime
from typing import List

from influxdb_client.client.influxdb_client_async import InfluxDBClientAsync
from influxdb_client.client.flux_table import FluxTable, TableList
from influxdb_client import Point

from lib.logger import LoggerMixin


class InfluxDBConnector(LoggerMixin):
    """InfluxDB connector"""
    def __init__(self) -> None:
        super().__init__()
        self.host = os.environ.get("INFLUXDB_HOST")
        self.org = os.environ.get("INFLUXDB_ORG")
        self.token = os.environ.get("INFLUXDB_TOKEN")
        self.bucket = os.environ.get("INFLUXDB_BUCKET")
    
    async def write_batch(self, data: List[dict], bucket: str = None) -> bool:
        """
        Write batch data
        """
        result = False
        if not bucket:
            bucket = self.bucket
        async with InfluxDBClientAsync(self.host, self.token, self.org) as client:
            write_api = client.write_api()
            try:
                for item in data:
                    point = Point.from_dict(item, write_precision='s')
                    result = await write_api.write(bucket, self.org, record=point, write_precision='s')
                self.log.info("event=write-influx-successful-total-records %i", len(data))
            except Exception as e:
                self.log.error("event=write-influxdb-failed: %s", e)
                result = True
        
        return result

    async def write(self, data: dict, bucket: str = None) -> bool:
        """
        Write data to configured bucket
        return True if it is successful, otherwise return false
        """
        result = False
        if not bucket:
            bucket = self.bucket
        async with InfluxDBClientAsync(self.host, self.token, self.org) as client:
            write_api = client.write_api()
            point = Point.from_dict(data, write_precision='s')
            try:
                result = await write_api.write(bucket, self.org, record=point, write_precision='s')
                self.log.info("event=write-influx-successful")
            except Exception as e:
                self.log.error("event=write-influxdb-failed: %s", e)
                result = True
        
        return result

    async def query(self, query: str, params: dict = None) -> TableList:
        """
        Run the query.
        """
        results = []
        async with InfluxDBClientAsync(self.host, self.token, self.org, timeout=30_000) as client:
            query_api = client.query_api()
            results = await query_api.query(query, org=self.org, params=params)

        return results

    async def get_all_device_id(self, bucket: str) -> List[str]:

        params = {
            '_bucket': bucket,
        }
        query = '''
            import "influxdata/influxdb/schema"
            schema.tagValues(bucket: _bucket, tag: "device_id")
            '''

        tables = await self.query(query, params)

        result = []

        for table in tables:
            
            for record in table.records:
                result.append(record.values.get('_value'))
        
        return result

    async def fetch_data(
        self,
        bucket: str,
        start: datetime,
        stop: datetime,
        measurement: str,
        keep_columns: List[str],
        group: List[str]
    ) -> list:
        """
        Get data from influxDB in data frame format
        """
        params = {
            '_start': start,
            '_stop': stop,
            '_bucket': bucket,
            '_measurement': measurement,
            '_columns': keep_columns,
            '_group': group,
        }

        results = []

        query = '''
            from(bucket: _bucket)
                |> range(start: _start, stop: _stop)
                |> filter(fn: (r) => r["_measurement"] == _measurement)
                |> filter(fn: (r) => r["device_id"] == _device_id)
                |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
                |> keep(columns: _columns)
                |> group(columns: _group)

            '''

        tables = await self.query(query, params)
    
        for table in tables:
            result = []
            for record in table.records:
                result.append([record.values.get(k) for k in params['_columns']])
            
            results.append(result)
        return results
    
    async def fetch_data_by_device_ids(
        self,
        bucket: str,
        start: datetime,
        stop: datetime,
        measurement: str,
        keep_columns: List[str],
        group: List[str],
        device_ids: List[str]
    ) -> list:
        """
        Get data from influxDB in data frame format
        """

        filter_condition = ''
        for i in range(len(device_ids)):
            filter_condition+= f'r["device_id"] == "{device_ids[i]}"'
            if i < len(device_ids) - 1:
                filter_condition+= ' or '

        filter = f'|> filter(fn: (r) => {filter_condition})'

        params = {
            '_start': start,
            '_stop': stop,
            '_bucket': bucket,
            '_measurement': measurement,
            '_columns': keep_columns,
            '_group': group,
        }
                
        query = f'''
            from(bucket: _bucket)
                |> range(start: _start, stop: _stop)
                |> filter(fn: (r) => r["_measurement"] == _measurement)
                {filter}
                |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
                |> keep(columns: _columns)
                |> group(columns: _group)

            '''
        results = []
        tables = await self.query(query, params)
    
        for table in tables:
            result = []
            for record in table.records:
                result.append([record.values.get(k) for k in params['_columns']])
            
            results.append(result)
        return results
