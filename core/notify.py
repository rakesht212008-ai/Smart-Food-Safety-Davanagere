from django.contrib.auth.models import User
from django.db.models import Q
from .models import Notification
from .roles import OFFICER


def notify(users, message, link=''):
    Notification.objects.bulk_create(
        [Notification(user=u, message=message[:255], link=link) for u in users])


def officers():
    return User.objects.filter(Q(groups__name=OFFICER) | Q(is_superuser=True), is_active=True).distinct()


def notify_officers(message, link='/officer/'):
    notify(officers(), message, link)
