from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Business, Licence, CleaningSubmission, Payment, Inspection
from .roles import is_officer, INSPECTOR
class BusinessForm(forms.ModelForm):
    class Meta: model = Business; fields = '__all__'
class LicenceForm(forms.ModelForm):
    class Meta: model = Licence; fields = '__all__'
class CleaningForm(forms.ModelForm):
    class Meta: model = CleaningSubmission; fields = ['business','month','checklist','photo','notes']
class PaymentForm(forms.ModelForm):
    class Meta: model = Payment; fields = '__all__'

DATE = forms.DateInput(attrs={'type': 'date'})


class OfficerLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not is_officer(user):
            raise ValidationError('This account is not a Food Officer account.')


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Inspection
        fields = ['business', 'inspector', 'scheduled_for']
        widgets = {'scheduled_for': DATE}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['inspector'].queryset = User.objects.filter(groups__name=INSPECTOR, is_active=True)

    def clean(self):
        data = super().clean()
        business, inspector = data.get('business'), data.get('inspector')
        if business and inspector and not business.ward.inspectors.filter(pk=inspector.pk).exists():
            self.add_error('inspector', f'This inspector is not assigned to Ward {business.ward.number}.')
        return data


class ReportForm(forms.ModelForm):
    outcome = forms.ChoiceField(choices=[('pass', 'Pass'), ('fail', 'Fail')])

    class Meta:
        model = Inspection
        fields = Inspection.CHECKS + ['outcome', 'remarks', 'action_required', 'follow_up_date', 'photo', 'report']
        widgets = {'follow_up_date': DATE}

    def clean(self):
        data = super().clean()
        if data.get('outcome') == 'fail' and not data.get('action_required'):
            self.add_error('action_required', 'Write the action required for a failed inspection.')
        return data
