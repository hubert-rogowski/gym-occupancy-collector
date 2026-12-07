FROM python:3.13-slim
ENV TZ=Europe/Warsaw

RUN apt-get update && apt-get install -y chromium chromium-driver tzdata

WORKDIR /usr/local/app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]