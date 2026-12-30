from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.static import serve
from .models import Ward, Licence, CleaningSubmission, Inspection
from .forms import ScheduleForm, ReportForm
from .notify import notify, notify_officers
from .roles import INSPECTOR, is_officer, officer_required, official_required


@officer_required
def officer_dashboard(request):
    today = timezone.localdate()
    inspections = Inspection.objects.select_related('business__ward', 'inspector')
    return render(request, 'core/officer_dashboard.html', {
        'cleaning': CleaningSubmission.objects.filter(status='pending').select_related('business__ward'),
        'licences': Licence.objects.filter(status='pending').select_related('business'),
        'expiring': Licence.objects.filter(
            expiry_date__lte=today + timezone.timedelta(days=90)).select_related('business').order_by('expiry_date'),
        'pending': inspections.filter(outcome='pending').order_by('scheduled_for'),
        'completed': inspections.exclude(outcome='pending').order_by('-submitted_at')[:50],
        'unassigned': Ward.objects.filter(inspectors__isnull=True).count(),
    })


@officer_required
@require_POST
def review(request, kind, pk):
    model, allowed = {'cleaning': (CleaningSubmission, ['approved', 'rejected']),
                      'licence': (Licence, ['verified', 'expired'])}.get(kind, (None, []))
    status = request.POST.get('status')
    if status not in allowed:
        raise PermissionDenied
    obj = get_object_or_404(model, pk=pk)
    obj.status = status
    if kind == 'cleaning':
        obj.inspector_remarks = request.POST.get('remarks', '')
    obj.save()
    messages.success(request, f'{obj.business.name}: marked {status}.')
    return redirect('officer_dashboard')


@officer_required
def assign_wards(request):
    inspectors = User.objects.filter(groups__name=INSPECTOR, is_active=True).order_by('username')
    wards = Ward.objects.prefetch_related('inspectors').order_by('number')
    if request.method == 'POST':
        ward = get_object_or_404(Ward, pk=request.POST.get('ward'))
        chosen = inspectors.filter(pk__in=request.POST.getlist('inspectors'))
        added = [u for u in chosen if u not in ward.inspectors.all()]
        ward.inspectors.set(chosen)
        notify(added, f'You have been assigned to Ward {ward.number}', '/')
        messages.success(request, f'Ward {ward.number} updated.')
        return redirect(f'/officer/wards/#ward-{ward.number}')
    return render(request, 'core/assign_wards.html', {'wards': wards, 'inspectors': inspectors})


@officer_required
def schedule(request):
    form = ScheduleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Inspection scheduled and inspector notified.')
        return redirect('officer_dashboard')
    return render(request, 'core/form.html', {'form': form, 'heading': 'Schedule inspection'})


@official_required
def my_inspections(request):
    items = Inspection.objects.filter(inspector=request.user).select_related('business__ward')
    return render(request, 'core/my_inspections.html', {'items': items.order_by('-scheduled_for')})


@login_required
def inspection_detail(request, pk):
    item = get_object_or_404(Inspection, pk=pk)
    mine = item.inspector_id == request.user.pk
    if not (mine or is_officer(request.user)):
        raise PermissionDenied
    if item.outcome != 'pending' or not mine:
        return render(request, 'core/report.html', {'item': item})
    form = ReportForm(request.POST or None, request.FILES or None, instance=item)
    if request.method == 'POST' and form.is_valid():
        item = form.save(commit=False)
        item.submitted_at = timezone.now()
        item.save()
        notify_officers(f'Inspection report: {item.business.name} - {item.get_outcome_display()}',
                        f'/inspections/{item.pk}/')
        messages.success(request, 'Report submitted.')
        return redirect('inspection_detail', pk=item.pk)
    return render(request, 'core/form.html',
                  {'form': form, 'heading': f'Inspection report: {item.business.name}'})


@login_required
def notifications(request):
    if request.method == 'POST':
        request.user.notifications.filter(read=False).update(read=True)
        return redirect('notifications')
    return render(request, 'core/notifications.html', {'items': request.user.notifications.all()[:100]})


@official_required
def protected_media(request, path):
    return serve(request, path, document_root=settings.MEDIA_ROOT)
