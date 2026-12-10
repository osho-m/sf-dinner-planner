FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# non-root user; PORT is set by the host (Render), 7860 by default
RUN useradd -m -u 1000 user && chown -R user /app
USER user
ENV WEB_MODE=live PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
