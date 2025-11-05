FROM python:3.12.10-alpine
WORKDIR /app
COPY req.txt .
RUN pip install --no-cache-dir -r req.txt
COPY . .
CMD ["python", "bot.py"]