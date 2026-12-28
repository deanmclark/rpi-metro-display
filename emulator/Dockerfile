FROM python:3.9-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app:/app/emulator
ADD https://raw.githubusercontent.com/hzeller/rpi-rgb-led-matrix/master/fonts/6x10.bdf /fonts/6x10.bdf
ADD https://raw.githubusercontent.com/hzeller/rpi-rgb-led-matrix/master/fonts/4x6.bdf /fonts/4x6.bdf
COPY requirements.txt /tmp/requirements.txt
# Only what the display imports; the rest of requirements.txt needs a compiler on arm64
RUN pip install --no-cache-dir -c /tmp/requirements.txt flask requests
WORKDIR /app
CMD ["python", "emulator/run.py"]
