from django.core.management.base import BaseCommand
from core.models import Ward
class Command(BaseCommand):
    help = 'Create the 45 ward slots for Davanagere City Corporation pilot'
    def handle(self,*args,**kwargs):
        created=0
        for n in range(1,46):
            _,c=Ward.objects.get_or_create(number=n,defaults={'name':f'Ward {n}'})
            created+=int(c)
        self.stdout.write(self.style.SUCCESS(f'45 ward slots ready; {created} created.'))
