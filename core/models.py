from django.db import models
from django.contrib.auth.models import User
class Ward(models.Model):
    number = models.PositiveSmallIntegerField(unique=True)
    name = models.CharField(max_length=100, blank=True)
    inspectors = models.ManyToManyField(User, blank=True, related_name='assigned_wards')
    def __str__(self): return f'Ward {self.number}'
class Business(models.Model):
    TYPES = [('shop','Shop'),('hotel','Hotel'),('food','Food business'),('other','Other')]
    name = models.CharField(max_length=180)
    owner = models.CharField(max_length=140)
    business_type = models.CharField(max_length=20, choices=TYPES, default='shop')
    ward = models.ForeignKey(Ward, on_delete=models.PROTECT, related_name='businesses')
    address = models.TextField()
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name
class Licence(models.Model):
    TYPES = [('trade','Municipal trade licence'),('fssai','FSSAI')]
    STATUSES = [('pending','Pending'),('verified','Verified'),('expired','Expired'),('na','Not applicable')]
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='licences')
    licence_type = models.CharField(max_length=10, choices=TYPES)
    number = models.CharField(max_length=100, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUSES, default='pending')
    document = models.FileField(upload_to='licences/%Y/%m/', blank=True)
    renewal_requested = models.BooleanField(default=False)
    def __str__(self): return f'{self.business} - {self.get_licence_type_display()}'
class CleaningSubmission(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='cleaning_submissions')
    month = models.DateField(help_text='Use the first day of the reporting month')
    checklist = models.JSONField(default=dict, blank=True)
    photo = models.ImageField(upload_to='cleaning/%Y/%m/')
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=[('pending','Pending review'),('approved','Approved'),('rejected','Rejected')], default='pending')
    inspector_remarks = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    class Meta: unique_together = [('business','month')]
class Inspection(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE)
    inspector = models.ForeignKey(User, on_delete=models.PROTECT)
    scheduled_for = models.DateField()
    outcome = models.CharField(max_length=12, choices=[('pending','Pending'),('pass','Pass'),('fail','Fail')], default='pending')
    remarks = models.TextField(blank=True)
    report = models.FileField(upload_to='inspection_reports/', blank=True)
    premises_clean = models.BooleanField('Premises are clean', default=False)
    safe_water = models.BooleanField('Safe drinking water', default=False)
    food_storage = models.BooleanField('Food stored and covered properly', default=False)
    pest_control = models.BooleanField('No pests / pest control done', default=False)
    staff_hygiene = models.BooleanField('Staff hygiene is satisfactory', default=False)
    waste_disposal = models.BooleanField('Waste disposed properly', default=False)
    action_required = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to='inspection_photos/', blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    CHECKS = ['premises_clean', 'safe_water', 'food_storage', 'pest_control', 'staff_hygiene', 'waste_disposal']
    def checklist_results(self):
        return [(self._meta.get_field(f).verbose_name, getattr(self, f)) for f in self.CHECKS]
    def __str__(self): return f'{self.business} - {self.scheduled_for}'
class Payment(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE)
    purpose = models.CharField(max_length=160)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reference = models.CharField(max_length=100, blank=True)
    paid_on = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=[('pending','Pending'),('paid','Paid'),('failed','Failed')], default='pending')
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=200, blank=True)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-created_at', '-pk']
    def __str__(self): return self.message
