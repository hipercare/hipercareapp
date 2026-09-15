"""Restricted Celery application with no Django or HTTP initialization."""

from __future__ import annotations

import os

from celery import Celery
from kombu import Exchange, Queue

app = Celery(
    "hipercare_ai_worker",
    broker=os.getenv("CELERY_BROKER_URL", "memory://"),
    include=["hipercare_ai_worker.tasks"],
)
app.conf.update(
    result_backend=None,
    task_ignore_result=True,
    task_store_errors_even_if_ignored=False,
    accept_content=["json"],
    task_serializer="json",
    result_serializer="json",
    enable_utc=True,
    timezone="UTC",
    task_default_queue="ai",
    task_default_exchange="hipercare.tasks",
    task_default_exchange_type="direct",
    task_default_routing_key="ai",
    task_create_missing_queues=False,
    task_queues=(
        Queue(
            "ai",
            exchange=Exchange("hipercare.tasks", type="direct", durable=True),
            routing_key="ai",
            durable=True,
            queue_arguments={"x-queue-type": "quorum"},
        ),
    ),
    broker_transport_options={"confirm_publish": True},
    broker_connection_timeout=5,
    broker_heartbeat=30,
    broker_connection_retry_on_startup=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_cancel_long_running_tasks_on_connection_loss=True,
    worker_prefetch_multiplier=1,
    worker_send_task_events=False,
    task_send_sent_event=False,
    control_queue_durable=False,
    control_queue_exclusive=True,
    event_queue_durable=False,
    event_queue_exclusive=True,
)
