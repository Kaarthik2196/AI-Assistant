r"""
management/commands/expire_subscriptions.py
────────────────────────────────────────────
GoF Pattern: Command
────────────────────────────────────────────
Thin Django management command that delegates all business logic to the
SubscriptionExpiryService Facade.  Keeps the command layer a pure transport
mechanism (CLI → Service), consistent with the thin-view / thin-command
convention used throughout this project.

Usage:
    python manage.py expire_subscriptions

Schedule (Linux/Mac cron — runs daily at midnight):
    0 0 * * * cd /path/to/backend && python manage.py expire_subscriptions >> /var/log/expiry.log 2>&1

Schedule (Windows Task Scheduler):
    Program : python.exe
    Arguments: manage.py expire_subscriptions
    Start in : C:\path\to\backend
"""

from django.core.management.base import BaseCommand

from api.services.subscription_expiry_service import SubscriptionExpiryService


class Command(BaseCommand):
    help = (
        "Scan all non-FREE subscriptions whose billing period has ended "
        "and downgrade them to the FREE tier if no renewal payment is found."
    )

    def handle(self, *args, **options) -> None:
        self.stdout.write(self.style.NOTICE("Running subscription expiry sweep..."))

        service = SubscriptionExpiryService()
        downgraded = service.run()

        if downgraded:
            self.stdout.write(
                self.style.WARNING(
                    f"Downgraded {len(downgraded)} user(s) to FREE tier: "
                    + ", ".join(downgraded)
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("No expired subscriptions found. All users are up to date.")
            )
