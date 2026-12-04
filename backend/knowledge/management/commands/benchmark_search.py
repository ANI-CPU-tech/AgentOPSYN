"""Compare hybrid search with the keyword-only baseline."""

from django.core.management.base import BaseCommand, CommandError

from accounts.models import Organization
from knowledge import benchmarks, retriever


class Command(BaseCommand):
    help = "Score hybrid search against a keyword-only baseline."

    def add_arguments(self, parser):
        parser.add_argument("--org", required=True, help="Organization slug")

    def handle(self, *args, **options):
        try:
            org = Organization.objects.get(slug=options["org"])
        except Organization.DoesNotExist:
            raise CommandError("No organization has that slug.")

        def hybrid(query, top_k=5):
            return retriever.hybrid_search(query, str(org.id), top_k=top_k)

        def keyword(query, top_k=5):
            return retriever.keyword_search(query, str(org.id), top_k=top_k)

        baseline = benchmarks.score(keyword, benchmarks.BENCHMARKS)
        improved = benchmarks.score(hybrid, benchmarks.BENCHMARKS)
        self.stdout.write(f"keyword-only: {baseline:.2%}")
        self.stdout.write(f"hybrid:       {improved:.2%}")
        if improved < baseline:
            raise CommandError("Hybrid search scored worse than keyword search.")
        self.stdout.write(
            self.style.SUCCESS(
                f"Search benchmark passed ({len(benchmarks.BENCHMARKS)} questions)."
            )
        )
