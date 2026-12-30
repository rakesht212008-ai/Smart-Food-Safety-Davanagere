from django.urls import path
from django.contrib.auth import views as auth_views
from . import views, officer_views as ov
from .forms import OfficerLoginForm
urlpatterns=[path('',views.dashboard,name='dashboard'),path('register/',views.register,name='register'),path('login/',auth_views.LoginView.as_view(template_name='core/login.html'),name='login'),path('logout/',auth_views.LogoutView.as_view(),name='logout'),path('business/add/',views.create_business,name='business_add'),path('licence/add/',views.create_licence,name='licence_add'),path('cleaning/add/',views.create_cleaning,name='cleaning_add'),path('payment/add/',views.create_payment,name='payment_add'),path('licence/<int:pk>/download/',views.download_licence,name='licence_download'),path('payment/<int:pk>/receipt/',views.receipt,name='payment_receipt')]

urlpatterns += [
    path('officer/login/', auth_views.LoginView.as_view(template_name='core/login.html', authentication_form=OfficerLoginForm, next_page='/officer/', extra_context={'heading': 'Food Officer Login'}), name='officer_login'),
    path('officer/', ov.officer_dashboard, name='officer_dashboard'),
    path('officer/wards/', ov.assign_wards, name='assign_wards'),
    path('officer/schedule/', ov.schedule, name='schedule'),
    path('officer/review/<str:kind>/<int:pk>/', ov.review, name='review'),
    path('inspections/', ov.my_inspections, name='my_inspections'),
    path('inspections/<int:pk>/', ov.inspection_detail, name='inspection_detail'),
    path('notifications/', ov.notifications, name='notifications'),
]
