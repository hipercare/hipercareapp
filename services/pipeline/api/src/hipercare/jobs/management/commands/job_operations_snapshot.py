import json

from django.core.management.base import BaseCommand

from hipercare.jobs.operations import operational_snapshot


class Command(BaseCommand):
    help = "Read-only aggregate job/delivery snapshot; no identifiers or SLO claims."

    def handle(self, *args, **options):
        self.stdout.write(json.dumps(operational_snapshot(), sort_keys=True))
