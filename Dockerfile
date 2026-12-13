FROM python:3.12-slim
WORKDIR /app
COPY server.py energy.py extensions.py operations.py ./
COPY public ./public
ENV PYTHONUNBUFFERED=1 PORT=8080
EXPOSE 8080
CMD ["python", "server.py"]
