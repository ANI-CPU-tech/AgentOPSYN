"""Rebuild search data with the current embedding model (Stage 4)."""

from django.core.management.base import BaseCommand, CommandError

from accounts.models import Organization
from integrations.models import Event
from knowledge.tasks import chunk_and_embed
from runbooks.models import Runbook


class Command(BaseCommand):
    help = "Queue every event and runbook to be embedded with the current model."

    def add_arguments(self, parser):
        parser.add_argument("--org", required=True, help="Organization slug")
        parser.add_argument("--runbooks-only", action="store_true")
        parser.add_argument("--events-only", action="store_true")
        parser.add_argument("--include-drafts", action="store_true")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        try:
            org = Organization.objects.get(slug=options["org"])
        except Organization.DoesNotExist:
            raise CommandError("No organization has that slug.")
        if options["runbooks_only"] and options["events_only"]:
            raise CommandError("Choose runbooks or events, not both.")

        runbooks = Runbook.objects.filter(org=org, is_archived=False)
        if not options["include_drafts"]:
            runbooks = runbooks.filter(status="published")
        events = Event.objects.filter(org=org)

        if options["dry_run"]:
            self.stdout.write(
                f"Would embed {events.count()} events and {runbooks.count()} runbooks."
            )
            return

        if not options["events_only"]:
            for pk in runbooks.values_list("pk", flat=True).iterator():
                chunk_and_embed.delay(runbook_id=str(pk), source_type="runbook")
        if not options["runbooks_only"]:
            for pk in events.values_list("pk", flat=True).iterator():
                chunk_and_embed.delay(event_id=str(pk), source_type="event")
        self.stdout.write(
            self.style.SUCCESS(
                f"Queued {events.count()} events and {runbooks.count()} runbooks."
            )
        )
