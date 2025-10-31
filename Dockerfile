FROM python:3.12

RUN python3 -m pip install --upgrade pip

ENV APP_HOME=/app

WORKDIR ${APP_HOME}
COPY . $APP_HOME

RUN python3 -m pip install -r requirements.txt
# Run as a normal user
RUN groupadd -g 999 appuser && useradd -r -u 999 -g appuser appuser
RUN chown -R appuser:appuser ${APP_HOME}
USER appuser

ENTRYPOINT [ "/bin/bash" ]
CMD [ "start.sh" ]