FROM python:3.9-slim
WORKDIR /app
COPY us.py .
RUN pip install flask requests
CMD ["python", "us.py"]