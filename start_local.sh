
# influxdb
export INFLUXDB_HOST=""
export INFLUXDB_ORG=""
export INFLUXDB_TOKEN=""
export INFLUXDB_BUCKET="datalogger"
# kafka
export KAFKA_HOST=""
export KAFKA_USERNAME=""
export KAFKA_PASSWORD=""
export KAFKA_GROUP_ID="my-group"
export KAFKA_TOPIC="Datalogger"
export APP_HOME=$(dirname "$(readlink -f "$0")")
export SRC_PATH=${APP_HOME}/src

python3  ${SRC_PATH}/main.py