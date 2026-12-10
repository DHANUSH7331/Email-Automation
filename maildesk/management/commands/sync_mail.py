from django.core.management.base import BaseCommand, CommandError
from maildesk.services import IntegrationError, sync_inbox


class Command(BaseCommand):
    help = 'Fetch and classify the next inbox batch through Composio and the configured AI model.'

    def handle(self, *args, **options):
        try:
            count = sync_inbox()
        except IntegrationError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(self.style.SUCCESS(f'Classified {count} email(s) in this batch.'))
