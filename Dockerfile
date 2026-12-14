FROM python:3.12-slim
WORKDIR /app
COPY server.py energy.py extensions.py operations.py reconciliation.py waze_traffic.py coverage_registry.py ni_grid.py seismic.py rainfall.py met_forecast.py scottish_roadworks.py met_warnings.py nrw.py ./
COPY public ./public
RUN groupadd -r britain && useradd -r -g britain -d /app -s /usr/sbin/nologin britain && mkdir -p /tmp/britain-live && chown britain:britain /tmp/britain-live
USER britain
ENV PYTHONUNBUFFERED=1 PORT=8080
EXPOSE 8080
CMD ["python", "server.py"]
