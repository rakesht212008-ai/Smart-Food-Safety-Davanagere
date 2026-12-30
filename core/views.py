from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.http import FileResponse, Http404, HttpResponse
from django.utils import timezone
from django.db.models import Q
from .models import Business, Ward, Licence, CleaningSubmission, Inspection, Payment
from .roles import is_officer, is_inspector, official_required
from .forms import BusinessForm, LicenceForm, CleaningForm, PaymentForm

def restrict(form_class, user):
    if is_officer(user): return form_class
    hidden={BusinessForm:['verified'],LicenceForm:['status','renewal_requested'],PaymentForm:['status']}[form_class]
    class Limited(form_class):
        class Meta(form_class.Meta): fields=None; exclude=hidden
    return Limited
def dashboard(request):
    q=request.GET.get('q','')
    businesses=Business.objects.select_related('ward').filter(Q(name__icontains=q)|Q(owner__icontains=q)|Q(address__icontains=q)) if q else Business.objects.select_related('ward').all()
    if is_inspector(request.user) and not is_officer(request.user): businesses=businesses.filter(ward__inspectors=request.user)
    context={'businesses':businesses[:200], 'business_count':Business.objects.count(),'ward_count':Ward.objects.count(),'pending_cleaning':CleaningSubmission.objects.filter(status='pending').count(),'pending_inspections':Inspection.objects.filter(outcome='pending').count(),'expiring':Licence.objects.filter(expiry_date__gte=timezone.localdate(),expiry_date__lte=timezone.localdate()+timezone.timedelta(days=90)).count()}
    return render(request,'core/dashboard.html',context)
def register(request):
    form=UserCreationForm(request.POST or None)
    if request.method=='POST' and form.is_valid(): user=form.save(); login(request,user); return redirect('/')
    return render(request,'core/form.html',{'form':form,'heading':'Create account'})
@login_required
def create_business(request):
    form=restrict(BusinessForm,request.user)(request.POST or None)
    if request.method=='POST' and form.is_valid(): form.save(); return redirect('/')
    return render(request,'core/form.html',{'form':form,'heading':'Register business'})
@login_required
def create_licence(request):
    form=restrict(LicenceForm,request.user)(request.POST or None,request.FILES or None)
    if request.method=='POST' and form.is_valid(): form.save(); return redirect('/')
    return render(request,'core/form.html',{'form':form,'heading':'Licence details and original document upload'})
@login_required
def create_cleaning(request):
    form=CleaningForm(request.POST or None,request.FILES or None)
    if request.method=='POST' and form.is_valid(): form.save(); return redirect('/')
    return render(request,'core/form.html',{'form':form,'heading':'Monthly cleaning submission (photo required)'})
@login_required
def create_payment(request):
    form=restrict(PaymentForm,request.user)(request.POST or None)
    if request.method=='POST' and form.is_valid(): form.save(); return redirect('/')
    return render(request,'core/form.html',{'form':form,'heading':'Record payment'})
@official_required
def download_licence(request, pk):
    licence=get_object_or_404(Licence,pk=pk)
    if not licence.document: raise Http404('No document uploaded')
    return FileResponse(licence.document.open('rb'),as_attachment=True,filename=licence.document.name.split('/')[-1])
@official_required
def receipt(request, pk):
    p=get_object_or_404(Payment,pk=pk)
    try:
        from reportlab.pdfgen import canvas
        from io import BytesIO
        b=BytesIO(); c=canvas.Canvas(b); c.setFont('Helvetica-Bold',16); c.drawString(60,780,'Payment Receipt')
        c.setFont('Helvetica',11)
        lines=[f'Receipt ID: {p.pk}',f'Business: {p.business.name}',f'Purpose: {p.purpose}',f'Amount: INR {p.amount}',f'Reference: {p.reference or "Not provided"}',f'Date: {p.paid_on or "Not provided"}',f'Status: {p.get_status_display()}','This is a system-generated record; payment gateway verification may be required.']
        y=740
        for line in lines: c.drawString(60,y,line); y-=24
        c.save(); b.seek(0); return HttpResponse(b.getvalue(),content_type='application/pdf',headers={'Content-Disposition':f'attachment; filename=receipt-{p.pk}.pdf'})
    except ImportError: return HttpResponse('Install reportlab to generate PDF receipts: pip install reportlab',status=503)
