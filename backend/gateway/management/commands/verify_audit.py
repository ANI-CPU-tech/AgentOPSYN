"""Check the database hash chain and the outside anchor together (S16)."""

from django.core.management.base import BaseCommand

from gateway import audit, audit_anchor


class Command(BaseCommand):
    help = "Verify every organization's audit chain and outside anchor."

    def handle(self, *args, **options):
        failed = False
        for result in audit_anchor.verify_all():
            mark = "OK" if result["ok"] else "FAILED"
            self.stdout.write(
                f"{mark} {result['org_id']}: {result['detail']} "
                f"({result['lines']} anchored lines)"
            )
            failed = failed or not result["ok"]

        for org_id in audit.AuditEntry.objects.order_by().values_list(
            "org_id", flat=True
        ).distinct():
            ok, checked, bad = audit.verify_chain(org_id)
            if not ok:
                failed = True
                self.stdout.write(
                    self.style.ERROR(
                        f"FAILED {org_id}: hash chain breaks at sequence {bad} "
                        f"after {checked} entries"
                    )
                )
            elif not options["verbosity"] == 0:
                self.stdout.write(f"OK {org_id}: {checked} hash-chained entries")
        if failed:
            raise SystemExit(1)
        self.stdout.write(self.style.SUCCESS("Audit chain and anchors match."))
