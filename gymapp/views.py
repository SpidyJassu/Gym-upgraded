from django.shortcuts import render
from .models import *
from django.contrib import messages
from django.shortcuts import redirect
from django.utils import timezone

def home(request):
    return render(request, 'home.html')

def about(request):
    return render(request, 'about.html')

from django.contrib.auth import authenticate, login, logout

def admin_login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None and getattr(user, 'role', None) == 'ADMIN':
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'admin_login.html')

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or getattr(request.user, 'role', None) != 'ADMIN':
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('admin_login')
        return view_func(request, *args, **kwargs)        
    return wrapper

def member_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or getattr(request.user, 'role', None) != 'MEMBER':
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('member_login')
        return view_func(request, *args, **kwargs)        
    return wrapper

@admin_required
def admin_dashboard_view(request):
    total_members = MemberProfile.objects.count()
    active_memberships = MemberProfile.objects.filter(membership_end__gte=timezone.now().date()).count()
    today_registrations = MemberProfile.objects.filter(join_date=timezone.now().date()).count()
    pending_payments = Payment.objects.filter(status='PENDING').count()
    return render(request, 'admin_dashboard.html',{
        
        'total_members': total_members,
        'active_memberships': active_memberships,
        'today_registrations': today_registrations,
        'pending_payments': pending_payments
        })

def logout_view(request):
    logout(request)
    messages.info(request, 'Logout successful!')
    return redirect('home')

@admin_required
def admin_plans_list(request):
    plans = MembershipPlan.objects.all().order_by('duration')
    return render(request, 'admin_plans_list.html', {'plans': plans})

@admin_required
def admin_plan_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        fee = request.POST.get('fee')
        duration = request.POST.get('duration')
        description = request.POST.get('description')
        if name and duration and fee:
            MembershipPlan.objects.create(name=name, fee=fee, duration=duration, description=description)
            messages.success(request, 'Plan added successfully!')
            return redirect('admin_plans_list')
        else:
            messages.error(request, 'Please fill in all fields.')
    return render(request, 'admin_plan_form.html', {'mode':'add'})

@admin_required
def admin_plan_edit(request, plan_id):
    plan = MembershipPlan.objects.get(id=plan_id)
    if request.method == 'POST':
        name = request.POST.get('name')
        fee = request.POST.get('fee')
        duration = request.POST.get('duration')
        description = request.POST.get('description')

        if name and duration and fee:
            plan.name = name
            plan.fee = fee
            plan.duration = duration
            plan.description = description
            plan.save()
            messages.success(request, 'Plan updated successfully!')
            return redirect('admin_plans_list')
        else:
            messages.error(request, 'Please fill in all fields.')
    return render(request, 'admin_plan_form.html', {'mode':'edit', 'plan': plan})

@admin_required
def admin_plan_delete(request, plan_id):
    plan = MembershipPlan.objects.get(id=plan_id)
    if request.method == 'POST':
        plan.delete()
        messages.success(request, 'Plan deleted successfully!')
        return redirect('admin_plans_list')
    return redirect('admin_plans_list')

@admin_required
def admin_trainers_list(request):
    trainers = Trainer.objects.all().order_by('name')
    return render(request, 'admin_trainers_list.html', {'trainers': trainers})

@admin_required
def admin_trainer_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        specialization = request.POST.get('specialization')
        
        if name and mobile and specialization:
            Trainer.objects.create(
                name=name,
                mobile=mobile, 
                specialization=specialization, 
                )
            messages.success(request, 'Trainer added successfully!')
            return redirect('admin_trainers_list')
        else:
            messages.error(request, 'Please fill in all fields.')
    return render(request, 'admin_trainer_form.html', {'mode':'add'})

@admin_required
def admin_trainer_edit(request, trainer_id):
    trainer = Trainer.objects.get(id=trainer_id)
    if request.method == 'POST':
        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        specialization = request.POST.get('specialization')

        if name and mobile and specialization:
            trainer.name = name
            trainer.mobile = mobile
            trainer.specialization = specialization
            trainer.save()
            messages.success(request, 'Trainer updated successfully!')
            return redirect('admin_trainers_list')
        else:
            messages.error(request, 'Please fill in all fields.')
    return render(request, 'admin_trainer_form.html', {'mode':'edit', 'trainer': trainer})

@admin_required
def admin_trainer_delete(request, trainer_id):
    trainer = Trainer.objects.get(id=trainer_id)
    if request.method == 'POST':
        trainer.delete()
        messages.success(request, 'Trainer deleted successfully!')
        return redirect('admin_trainers_list')
    return redirect('admin_trainers_list')


@admin_required
def admin_members_list(request):
    search=request.GET.get('search','')

    members = MemberProfile.objects.all().select_related('user', 'membership_plan')


    if search:
        members = members.filter(
            full_name__icontains=search
            
        )
    for m in members:
        m.bmi, m.bmi_status = calculate_bmi(m.weight, m.height)
    return render(request, 'admin_members_list.html', {'members': members,'search':search})

@admin_required
def admin_member_add(request):
    plans = MembershipPlan.objects.all().order_by('duration')
    trainers = Trainer.objects.all().order_by('name')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        full_name = request.POST.get('full_name')
        mobile = request.POST.get('mobile')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        address = request.POST.get('address')
        height = request.POST.get('height')
        weight = request.POST.get('weight')
        target_weight = request.POST.get('target_weight')
        join_date = request.POST.get('join_date') or timezone.now().date()
        plan_id = request.POST.get('membership_plan_id')
        trainer_id = request.POST.get('trainer_id')
        

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists. Please choose a different username.')
            return redirect('admin_member_add')
        
        user = User.objects.create_user(
            username=username,
            password=password,
            role='MEMBER',
        )
        
        plan = MembershipPlan.objects.get(id=plan_id) if plan_id else None
        trainer = Trainer.objects.get(id=trainer_id) if trainer_id else None

        MemberProfile.objects.create(
            user=user,
            full_name=full_name,
            mobile=mobile,
            age=age,
            gender=gender,
            address=address,
            height=height,
            weight=weight,
            target_weight=target_weight,
            join_date=join_date,
            membership_plan=plan,
            trainer=trainer,
        )
        messages.success(request, 'Member added successfully!')
        return redirect('admin_members_list')
    return render(request, 'admin_member_form.html', {'mode':'add', 'plans': plans, 'trainers': trainers})

@admin_required
def admin_member_edit(request, member_id):
    member = MemberProfile.objects.get(id=member_id)
    plans = MembershipPlan.objects.all().order_by('duration')
    trainers = Trainer.objects.all().order_by('name')
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        mobile = request.POST.get('mobile')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        address = request.POST.get('address')
        height = request.POST.get('height')
        weight = request.POST.get('weight')
        join_date = request.POST.get('join_date') or timezone.now().date()
        plan_id = request.POST.get('membership_plan_id')
        trainer_id = request.POST.get('trainer_id')

        plan = MembershipPlan.objects.get(id=plan_id) if plan_id else None
        trainer = Trainer.objects.get(id=trainer_id) if trainer_id else None

        member.full_name = full_name
        member.mobile = mobile
        member.age = age
        member.gender = gender
        member.address = address
        member.height = height
        member.weight = weight
        member.target_weight = request.POST.get('target_weight')
        member.join_date = join_date
        member.membership_plan = plan
        member.trainer = trainer
        member.save()
        messages.success(request, 'Member updated successfully!')
        return redirect('admin_members_list')
    return render(request, 'admin_member_form.html', {'mode':'edit', 'member': member, 'plans': plans, 'trainers': trainers})

@admin_required
def admin_member_delete(request, member_id):
    member = MemberProfile.objects.get(id=member_id)
    if request.method == 'POST':
        user = member.user
        user.delete()
        member.delete()
        messages.success(request, 'Member deleted successfully!')
        return redirect('admin_members_list')
    return redirect('admin_members_list')

@admin_required
def admin_attendance_list(request):
    today = timezone.now().date()
    date = request.GET.get('date', today)
    
    attendances = Attendance.objects.all().select_related('member').filter(date=date).order_by('-time_in')
    members = MemberProfile.objects.all().order_by('full_name')
    member_id = request.GET.get('member_id')
    if member_id:
        attendances = attendances.filter(member_id=member_id)
    return render(request, 'admin_attendance_list.html', {'attendances': attendances, 'members': members, 'today': today, 'selected_member_id': member_id, 'selected_date': date})

@admin_required
def admin_attendance_add(request):
    members = MemberProfile.objects.all().order_by('full_name')
    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        date = request.POST.get('date')
        time_in = request.POST.get('time_in')

        if not member_id:
            messages.error(request, 'Please select a member.')
            return redirect('admin_attendance_add')

        member = MemberProfile.objects.get(id=member_id)
        attendance, created = Attendance.objects.get_or_create(
            member=member,
            date=date,
            defaults={'time_in': time_in}
        )

        if not created:
            attendance.time_in = time_in
            attendance.save()
            messages.info(request, 'Attendance updated successfully!')
        else:
         messages.success(request, 'Attendance added successfully!')
         return redirect('admin_attendance_list')
    return render(request, 'admin_attendance_form.html', {'members': members})

@admin_required
def admin_payments_list(request):
    member_id = request.GET.get('member_id')
    status = request.GET.get('status')
    payments = Payment.objects.select_related('member','plan').all().order_by('-payment_date')

    if member_id:
        payments = payments.filter(member__id=member_id)
    if status in ['PENDING', 'PAID']:
        payments = payments.filter(status=status) 


    members = MemberProfile.objects.all().order_by('full_name')
    return render(request, 'admin_payments_list.html', {'payments': payments, 'members': members, 'selected_member_id': member_id, 'selected_status': status})

from datetime import timedelta
@admin_required
def admin_payment_add(request):
    members = MemberProfile.objects.all().order_by('full_name')
    plans = MembershipPlan.objects.all().order_by('duration')
    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        plan_id = request.POST.get('plan_id')
        payment_date = request.POST.get('payment_date') or timezone.now().date()
        amount = request.POST.get('amount')
        mode = request.POST.get('mode')
        status = request.POST.get('status')
        notes = request.POST.get('notes')

        set_membership = request.POST.get('set_membership') 
        membership_start = request.POST.get('membership_start')

        if not member_id or not plan_id or not amount or not status:
            messages.error(request, 'Please fill in all fields.')
            return redirect('admin_payment_add')

 


        member = MemberProfile.objects.get(id=member_id)
        plan = MembershipPlan.objects.get(id=plan_id)

        if plan and plan.fee:
            total_paid = Payment.objects.filter(
                member=member, 
                plan=plan,
                status='PAID'
                ).aggregate(total=models.Sum('amount'))['total'] or 0
            
            if float(total_paid) + float(amount) > float(plan.fee):
                remaining_amount = float(plan.fee) - float(total_paid)
                messages.error(request, f'Total paid amount exceeds plan fee of {plan.fee}. Remaining amount: {remaining_amount}. Please adjust the payment amount.')
                return redirect('admin_payment_add')

            Payment.objects.create(
            member=member,
            plan=plan,
            mode=mode,
            payment_date=payment_date,
            amount=amount,
            status=status,
            notes=notes
        )
 
        if set_membership == 'on' and plan and membership_start:
            try:
                membership_start = timezone.datetime.strptime(membership_start, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, 'Invalid membership start date format. Please use YYYY-MM-DD.')
                return redirect('admin_payment_add')
            member.membership_plan = plan
            member.membership_start = membership_start
            member.membership_end = membership_start + timedelta(days=plan.duration*30)
            member.save()
        messages.success(request, 'Payment added successfully!')
        return redirect('admin_payments_list')
    return render(request, 'admin_payment_form.html', {'members': members, 'plans': plans})

def member_login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None and getattr(user, 'role', None) == 'MEMBER':
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('member_dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'member_login.html')

# @member_required
# def member_dashboard_view(request):
#     return render(request, 'member_dashboard.html'
#                 #   {
#                 #       'member_profile' : member_profile,
#                 #       'payments' : payments
#                 #   }
#                   )

@member_required
def member_attendance(request):
    member_profile = MemberProfile.objects.get(user=request.user)
    attendances = Attendance.objects.filter(member=member_profile).order_by('-date')
    return render(request, 'member_attendance.html',{'attendances':attendances})

from django.db.models import Sum
@member_required
def member_membership(request):
    member = request.user.member_profile
    days_remaining = None
    membership_status = None
    total_paid = 0
    remaining = None
    
    if member.membership_end:
        days_remaining = (member.membership_end - timezone.now().date()).days

        if days_remaining <= 0:
            days_remaining = 0
            membership_status = 'Expired'
        else:
            membership_status = 'Active'

    if member.membership_plan:
        agg = Payment.objects.filter(
            member=member,
            plan = member.membership_plan,
            status = 'PAID'
        ).aggregate(total=Sum('amount'))

        total_paid = agg['total'] or 0  

        if member.membership_plan.fee:
            remaining = float(member.membership_plan.fee) - float(total_paid)

    context = {
        'member': member,
        'days_remaining': days_remaining,
        'membership_status': membership_status,
        'total_paid': total_paid,
        'remaining': remaining
    }     

    return render(request, 'member_membership.html',context)

@member_required
def member_payments(request):
    member_profile = MemberProfile.objects.get(user=request.user)
    payments = Payment.objects.filter(member=member_profile).select_related('plan').order_by('-payment_date')
    return render(request, 'member_payments.html', {'payments': payments})

@member_required
def member_profile(request):
    member = request.user.member_profile
    return render(request, 'member_profile.html', {'member': member})

@member_required
def member_profile_edit(request):
    member = request.user.member_profile
    if request.method == 'POST':
        member.full_name = request.POST.get('full_name')
        member.mobile = request.POST.get('mobile')
        member.age = request.POST.get('age')
        member.address = request.POST.get('address')
        member.gender = request.POST.get('gender')
        member.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('member_profile')
    return render(request, 'member_profile_edit.html', {'member': member})

@member_required
def member_change_password(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if not request.user.check_password(current_password):
            messages.error(request, 'Current password is incorrect.')
            return redirect('member_change_password')
        
        if new_password != confirm_password:
            messages.error(request, 'New password and confirm password do not match.')
            return redirect('member_change_password')
        
        request.user.set_password(new_password)
        request.user.save()
        messages.success(request, 'Password changed successfully! Please log in with your new password.')
        return redirect('member_login')    
    return render(request, 'member_change_password.html')

def calculate_bmi(weight, height):
    if not weight or not height:
        return None, "No Data"
    
    height = float(height)/100

    bmi = float(weight) / (float(height) ** 2)

    if bmi < 18.5:
        status = "Underweight"
    elif bmi < 25:
        status = "Normal"
    elif bmi < 30:
        status = "Overweight"
    else:
        status = "Obese"

    return round(bmi, 2), status

def predict_goal(member):
    records = WeightHistory.objects.filter(member=member).order_by('date')

    if records.count() < 2 or not member.target_weight:
        return None, None

    weights = [r.weight for r in records]

    change = weights[-1] - weights[0]
    rate = change / (len(weights) - 1)

    if rate == 0:
        return None, None

    remaining_weight = member.target_weight - weights[-1]
    days_needed = int(remaining_weight / rate)

    return round(weights[-1] + rate, 2), abs(days_needed)

def calculate_fitness_score(member):
    score = 0


    bmi, _ = calculate_bmi(member.weight, member.height)
    if bmi:
        if 18.5 <= bmi <= 24.9:
            score += 40
        elif 25 <= bmi <= 29.9:
            score += 25
        else:
            score += 10

    
    total_days = Attendance.objects.filter(member=member).count()
    if total_days >= 20:
        score += 30
    elif total_days >= 10:
        score += 20
    else:
        score += 10

    
    weight_entries = WeightHistory.objects.filter(member=member).count()
    if weight_entries >= 10:
        score += 30
    elif weight_entries >= 5:
        score += 20
    else:
        score += 10

    return score



@member_required
def member_dashboard_view(request):
    member = request.user.member_profile

    
    if request.method == 'POST':
        new_weight = request.POST.get('weight')

        if new_weight:
            WeightHistory.objects.create(
                member=member,
                date=timezone.now().date(),
                weight=new_weight
            )
            member.weight = new_weight
            member.save()
            
            messages.success(request, "Weight added successfully!")

    
    bmi, bmi_status = calculate_bmi(member.weight, member.height)
    predicted_weight, days_needed = predict_goal(member)
    fitness_score = calculate_fitness_score(member)

    return render(request, 'member_dashboard.html', {
        'member': member,
        'bmi': bmi,
        'bmi_status': bmi_status,
        'predicted_weight': predicted_weight,
        'days_needed': days_needed,
        'fitness_score': fitness_score
    })
