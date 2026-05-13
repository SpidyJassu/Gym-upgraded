from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import *

# class CustomUserAdmin(UserAdmin):
#     model = User
#     list_display = ['username', 'email', 'role']
#     fieldsets = UserAdmin.fieldsets + (        
#         (None, {'fields': ('role',)}),
#     )

class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role Info', {'fields': ('role',)}),
    )
    list_display = ['username', 'email', 'role']

class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user','mobile', 'membership_plan','join_date']
    search_fields = ['full_name', 'user__username', 'mobile']
    list_filter = ['membership_plan', 'join_date']




admin.site.register(User, UserAdmin)
admin.site.register(Trainer)
admin.site.register(MembershipPlan)
admin.site.register(Payment)
admin.site.register(MemberProfile, MemberProfileAdmin)
admin.site.register(Attendance)
admin.site.register(WeightHistory)