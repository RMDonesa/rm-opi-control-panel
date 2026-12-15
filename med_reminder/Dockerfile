# Medication reminder: its own container so a dashboard restart never stops reminders.
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 TZ=Asia/Manila
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Code is bind-mounted read-only at /app/med_reminder (see docker/docker-compose.yml),
# so a code change only needs `docker restart med_reminder`.
CMD gunicorn -w 1 --threads 4 -b 0.0.0.0:${MED_PORT:-5055} "med_reminder.app:create_app()"
