# vm-qcvn-consumer
This service get data from kafka and save to influxdb

# Usage

## Local

- Create Python environment
```sh
python -m venv .venv
source .venv/bin/activate
```
- Install dependency
```
pip install -r requirements.txt
```
- Configure variables in [start_local.sh](start_local.sh)
- Run the application
```sh
./start_local.sh
```

## Docker

- Build the image
```sh
docker build --tag vm_qcvn_consumer .
```
- run the container
```sh
docker run --name db-service \
            -e INFLUXDB_HOST="127.0.0.1:8086" \
            -e INFLUXDB_ORG="my_org" \
            -e INFLUXDB_TOKEN="my_token" \
            -e INFLUXDB_BUCKET="my_bucket" \
            -e KAFKA_HOST="127.0.0.1:9094" \
            -e KAFKA_USERNAME="kafka" \
            -e KAFKA_PASSWORD="secret" \
            -e KAFKA_GROUP_ID="my-group" \
            -e KAFKA_TOPIC="my-topic" \
            vm_qcvn_consumer:latest
```
## Docker compose
```sh
docker compose up -d .
```


