from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Licence, Notification
from core.notify import officers, notify


class Command(BaseCommand):
    help = 'Notify officers about licences expiring within 30 days (run once a day)'

    def handle(self, *args, **options):
        today = timezone.localdate()
        due = Licence.objects.filter(expiry_date__gte=today, expiry_date__lte=today + timezone.timedelta(days=30))
        for licence in due:
            message = f'Licence expiring on {licence.expiry_date}: {licence}'[:255]
            new = [u for u in officers() if not Notification.objects.filter(user=u, message=message).exists()]
            notify(new, message, '/officer/')
        self.stdout.write(f'Checked {due.count()} licence(s).')
