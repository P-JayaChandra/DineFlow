from django.core.management.base import BaseCommand
from operations.rules import evaluate_policies, load_policy_catalog
import json

class Command(BaseCommand):
    help = "Inspect or evaluate DineFlow's offline operations policy catalog."

    def add_arguments(self, parser):
        parser.add_argument("--domain", default=None)
        parser.add_argument("--metrics", default="{}", help="JSON object of metric values")

    def handle(self, *args, **options):
        metrics = json.loads(options["metrics"])
        alerts = evaluate_policies(metrics, options["domain"])
        self.stdout.write(f"Loaded {len(load_policy_catalog())} local policies")
        self.stdout.write(json.dumps(alerts, indent=2))
