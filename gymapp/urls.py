from django.urls import path, include
from .views import *

urlpatterns = [
    path('', home, name='home'),
    path('about/', about, name='about'),
    path('admin-login/', admin_login_view, name='admin_login'),
    path('admin-dashboard/', admin_dashboard_view, name='admin_dashboard'),
    path('logout/', logout_view, name='logout'),
    path('admin_plans/', admin_plans_list, name='admin_plans_list'),
    path('admin_plans_add/', admin_plan_add, name='admin_plan_add'),
    path('admin_plans_edit/<int:plan_id>/', admin_plan_edit, name='admin_plan_edit'),
    path('admin_plans_delete/<int:plan_id>/', admin_plan_delete, name='admin_plan_delete'),

    path('admin_trainers/', admin_trainers_list, name='admin_trainers_list'),
    path('admin_trainers_add/', admin_trainer_add, name='admin_trainer_add'),
    path('admin_trainers_edit/<int:trainer_id>/', admin_trainer_edit, name='admin_trainer_edit'),
    path('admin_trainer_delete/<int:trainer_id>/', admin_trainer_delete, name='admin_trainer_delete'),
    path('admin_members/', admin_members_list, name='admin_members_list'),
    path('admin_members_add/', admin_member_add, name='admin_member_add'),

    path('admin_members_edit/<int:member_id>/', admin_member_edit, name='admin_member_edit'),
    path('admin_member_delete/<int:member_id>/', admin_member_delete, name='admin_member_delete'),
    path('admin_attendance/', admin_attendance_list, name='admin_attendance_list'),
    path('admin_attendance_add/', admin_attendance_add, name='admin_attendance_add'),

    path('admin_payments/', admin_payments_list, name='admin_payments_list'),
    path('admin_payments_add/', admin_payment_add, name='admin_payment_add'),

     path('member-login/', member_login_view, name='member_login'),
     path('member-dashboard/', member_dashboard_view, name='member_dashboard'),

     path('member-attendance/', member_attendance, name='member_attendance'),
     path('member-membership/', member_membership, name='member_membership'),

     path('member-payments/', member_payments, name='member_payments'),

     path('member-profile/', member_profile, name='member_profile'),
     path('member-profile-edit/', member_profile_edit, name='member_profile_edit'),
     path('member-change-password/', member_change_password, name='member_change_password'),


]
