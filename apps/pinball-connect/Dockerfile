FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY pinball_connect ./pinball_connect
RUN install -d -o 10001 -g 10001 -m 0700 /var/lib/pinball-connect
USER 10001:10001
EXPOSE 8000
ENV PINBALL_CONNECT_HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
CMD ["python", "-m", "pinball_connect"]
