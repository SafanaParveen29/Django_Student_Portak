from django.urls import path
from .import views

urlpatterns = [
    path('',views.home, name='home'),
    path('dashboard/',views.dashboard,name='dashboard'),
    path('user_login/',views.user_login,name='user_login'),
    path('user_logout/',views.user_logout,name='user_logout'),
    path('edit_users/',views.edit_users,name='edit_users'),
    path('credit/',views.credit,name='credit'),
    path('staff_login/',views.staff_login,name='staff_login'),    
    path('staff_logout/',views.staff_logout,name='staff_logout'),  
    path('addcredit/',views.addcredit,name='addcredit'),  
    path('vcredit/',views.vcredit,name='vcredit'),  
    path('addexam/',views.addexam,name='addexam'),  
    path('vexam/',views.vexam,name='vexam'),  
    path('hallticket/',views.hallticket,name='hallticket'),      
    path('verify/',views.verify,name='verify'),  
    path('qr_code_view/',views.qr_code_view,name='qr_code_view'), 
    path('qr_code_scan/', views.qr_code_scan, name='qr_code_scan'),     
    path('addsub/', views.addsub, name='addsub'),     
    path('vsub/', views.vsub, name='vsub'),   
    
]