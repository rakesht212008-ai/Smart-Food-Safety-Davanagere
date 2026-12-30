from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Business, Licence, CleaningSubmission, Payment, Inspection
from .notify import notify, notify_officers


@receiver(post_save, sender=Business)
def business_added(sender, instance, created, raw=False, **kwargs):
    if created and not raw:
        notify_officers(f'New business registered: {instance.name} (Ward {instance.ward.number})')


@receiver(post_save, sender=Licence)
def licence_added(sender, instance, created, raw=False, **kwargs):
    if created and not raw:
        notify_officers(f'Licence submitted: {instance}')


@receiver(post_save, sender=CleaningSubmission)
def cleaning_added(sender, instance, created, raw=False, **kwargs):
    if created and not raw:
        notify_officers(f'Hygiene photo to review: {instance.business.name}')


@receiver(post_save, sender=Payment)
def payment_added(sender, instance, created, raw=False, **kwargs):
    if created and not raw:
        notify_officers(f'Payment recorded: {instance.business.name}, INR {instance.amount}')


@receiver(post_save, sender=Inspection)
def inspection_scheduled(sender, instance, created, raw=False, **kwargs):
    if created and not raw:
        notify([instance.inspector],
               f'Inspection assigned: {instance.business.name} on {instance.scheduled_for}',
               f'/inspections/{instance.pk}/')
