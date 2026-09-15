"""Private operator-only, bounded polling; never expose as an HTTP endpoint."""

import json
from uuid import UUID

from django.core.management.base import BaseCommand, CommandError

from ehrfire_core.fhir_store.outbox import (
    dispatch_once,
    health,
    load_transport,
    reconcile,
    retry_dead_letter,
)


class Command(BaseCommand):
    help = "Inspect/reconcile EHRFire outbox; delivery requires a reviewed transport."

    def add_arguments(self, parser):
        modes = parser.add_mutually_exclusive_group(required=True)
        modes.add_argument("--status", action="store_true")
        modes.add_argument("--dispatch", action="store_true")
        modes.add_argument("--retry", type=UUID, metavar="EVENT_UUID")
        parser.add_argument("--limit", type=int, default=100)

    def handle(self, *args, **options):
        if options["status"]:
            result = {**health(), "missing_events": reconcile()}
            self.stdout.write(json.dumps(result, default=str, sort_keys=True))
            if result["missing_events"]:
                raise CommandError("Outbox evidence requires reviewed recovery")
        elif options["retry"]:
            if not retry_dead_letter(options["retry"]):
                raise CommandError("No retryable dead letter")
            self.stdout.write("Dead letter scheduled for retry.")
        else:
            if not 1 <= options["limit"] <= 1000:
                raise CommandError("Limit must be between 1 and 1000")
            transport = load_transport()  # No null/log-only success transport.
            count = 0
            for _ in range(options["limit"]):
                if not dispatch_once(transport):
                    break
                count += 1
            self.stdout.write(f"Delivery attempts: {count}")
