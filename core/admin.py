from django.contrib import admin
from .models import Ward, Business, Licence, CleaningSubmission, Inspection, Payment, Notification
admin.site.register([Ward, Business, Licence, CleaningSubmission, Inspection, Payment, Notification])
