FROM python:3.13-slim

WORKDIR /app
RUN mkdir -p /logsrv /logs

COPY app/requirements.txt /app/
RUN pip install -r requirements.txt

COPY app/ /app/
COPY logsrv/ /logsrv/

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV USERNAME=admin
ENV PASSWORD=labubu123
ENV LOG_HOST=127.0.0.1
ENV LOG_PORT=9009

EXPOSE 5000 9009

RUN echo '#!/bin/bash\n\
python /logsrv/logsrv.py &\n\
sleep 2\n\
python /app/app.py\n\
' > /start.sh && chmod +x /start.sh

CMD ["/start.sh"]
