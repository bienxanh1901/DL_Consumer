#!/bin/bash

export APP_HOME=$(dirname "$(readlink -f "$0")")
export SRC_PATH=${APP_HOME}/src

python3  ${SRC_PATH}/main.py