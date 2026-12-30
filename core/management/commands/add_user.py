from getpass import getpass
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError
from core.roles import OFFICER, INSPECTOR


class Command(BaseCommand):
    help = 'Create a Food Officer or Inspector account, or give the role to an existing user'

    def add_arguments(self, parser):
        parser.add_argument('username')
        parser.add_argument('--role', choices=['officer', 'inspector'], required=True)

    def handle(self, *args, **options):
        user = User.objects.filter(username=options['username']).first()
        if not user:
            password = getpass('Password: ')
            if not password or password != getpass('Password again: '):
                raise CommandError('Passwords are empty or do not match.')
            user = User.objects.create_user(options['username'], password=password)
        name = OFFICER if options['role'] == 'officer' else INSPECTOR
        user.groups.add(Group.objects.get_or_create(name=name)[0])
        self.stdout.write(self.style.SUCCESS(f'{user.username} is now: {name}'))
