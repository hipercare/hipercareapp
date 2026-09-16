from django.core.management.base import BaseCommand

from hipercare.jobs.delivery import reconcile_jobs


class Command(BaseCommand):
    help = "One bounded delivery/recovery pass. No clinical/model activation or database migration."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=100)
        parser.add_argument(
            "--adopt-legacy",
            action="store_true",
            help="Explicitly record missing intents for pre-M08 queued jobs",
        )

    def handle(self, *args, **options):
        result = reconcile_jobs(limit=options["limit"], adopt_legacy=options["adopt_legacy"])
        self.stdout.write(
            f"Recovered {result['recovered']}; adopted {result['adopted']}; "
            f"examined {result['examined_deliveries']}"
        )
