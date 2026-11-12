from django.core.management.base import BaseCommand

from api.tasks import TASK_STATUS_CHANNEL, run_task_status_bridge


class Command(BaseCommand):
    help = (
        "Subscribe to Redis task_status_updates and forward payloads "
        "to the Channels task_updates WebSocket group."
    )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS(f"Bridging Redis channel {TASK_STATUS_CHANNEL} → Channels")
        )
        run_task_status_bridge()
