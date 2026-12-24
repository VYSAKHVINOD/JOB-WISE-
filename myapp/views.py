import weasyprint
import re
import random
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.conf import settings
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Count
from django.db.models.functions import TruncMonth
from .forms import SocialPostForm 
from django.core.files.storage import FileSystemStorage
from .models import Resume, ResumeEducation, ResumeExperience, ResumeProject, ResumeSkill, ResumeCertificate
from .models import Company, Job, Application, ApplicationAttachment, JobSeeker, Message, Feedback, CalendarEvent, SavedJob, SocialPost, Follow, AdminNotice, User, Connection


# =========================================
# 1. AUTHENTICATION & LOGOUT
# =========================================

# In myapp/views.py

@never_cache
def login_view(request):
    # 1. Auto-Redirect if already logged in
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        elif hasattr(request.user, 'company'):
            return redirect('company_dashboard')
        else:
            return redirect('user_dashboard')

    error_message = None

    if request.method == 'POST':
        # --- MISSING LINES RESTORED HERE ---
        username_input = request.POST.get('username')
        password_input = request.POST.get('password')
        # -----------------------------------

        # Smart Login: Allow Email OR Username
        if username_input and '@' in username_input:
            try:
                user_obj = User.objects.get(email=username_input)
                username_input = user_obj.username
            except User.DoesNotExist:
                pass

        user = authenticate(request, username=username_input, password=password_input)

        if user is not None:
            if not user.is_active:
                return render(request, 'auth/login.html', {'error': 'Your account has been suspended.'})

            login(request, user)

            # --- SECURITY & REDIRECT LOGIC ---
            if user.is_superuser:
                # Admin: Expire session on browser close (Secure)
                request.session.set_expiry(0)
                return redirect('admin_dashboard')

            elif hasattr(user, 'company'):
                # Company: Keep logged in for 2 weeks
                request.session.set_expiry(1209600)
                if not user.company.description:
                    return redirect('company_profile_setup')
                return redirect('company_dashboard')
            else:
                # User: Keep logged in for 2 weeks
                request.session.set_expiry(1209600)
                try:
                    if not hasattr(user, 'jobseeker') or not user.jobseeker.phone:
                        return redirect('user_profile_setup')
                except:
                    return redirect('user_profile_setup')
                return redirect('user_dashboard')
        else:
            error_message = "Invalid username or password"

    return render(request, 'auth/login.html', {'error': error_message})


def logout_view(request):
    logout(request)

    # 1. Create the response object (redirect to login)
    response = redirect('login')

    # 2. NUCLEAR OPTION: Tell the browser to wipe everything
    # This clears the cache so the "Back" button finds nothing to load.
    response['Clear-Site-Data'] = '"cache", "cookies", "storage", "executionContexts"'

    return response


# =========================================
# 2. REGISTRATION
# =========================================


@never_cache
@ensure_csrf_cookie
def register_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')

        # 1. Validation: Match
        if password != password_confirm:
            return render(request, 'auth/login.html', {'error': 'Passwords do not match', 'screen': 'register_user'})

        # 2. Validation: Strength
        if len(password) < 5:
            return render(request, 'auth/login.html', {'error': 'Password must be at least 5 characters long', 'screen': 'register_user'})
        if not re.search(r"\d", password):
            return render(request, 'auth/login.html', {'error': 'Password must contain at least one digit', 'screen': 'register_user'})
        if not re.search(r"[A-Z]", password):
            return render(request, 'auth/login.html', {'error': 'Password must contain at least one uppercase letter', 'screen': 'register_user'})

        # Check if username is taken
        if User.objects.filter(username=username).exists():
            return render(request, 'auth/login.html', {'error': 'Username already taken', 'screen': 'register_user'})

        # 3. Create User (Active by default)
        user = User.objects.create_user(username=username, email=email, password=password, first_name=name)

        # 4. Create Profile
        JobSeeker.objects.create(user=user)

        # 5. Log them in immediately
        login(request, user)
        return redirect('jobseeker_intro')  # Show welcome intro on first registration

    # GET: render login page with the register_user screen active
    return render(request, 'auth/login.html', {'screen': 'register_user'})




@never_cache
@ensure_csrf_cookie
def register_company(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        company_name = request.POST.get('company_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        location = request.POST.get('location')

        # 1. Validation: Match
        if password != password_confirm:
            return render(request, 'auth/login.html', {'error': 'Passwords do not match', 'screen': 'register_company'})

        # 2. Validation: Strength
        if len(password) < 5:
            return render(request, 'auth/login.html', {'error': 'Password must be at least 5 characters long', 'screen': 'register_company'})
        if not re.search(r"\d", password):
            return render(request, 'auth/login.html', {'error': 'Password must contain at least one digit', 'screen': 'register_company'})
        if not re.search(r"[A-Z]", password):
            return render(request, 'auth/login.html', {'error': 'Password must contain at least one uppercase letter', 'screen': 'register_company'})

        if User.objects.filter(username=username).exists():
            return render(request, 'auth/login.html', {'error': 'Username already taken', 'screen': 'register_company'})

        # 3. Create User (Active by default)
        user = User.objects.create_user(username=username, email=email, password=password)

        # 4. Create Profile (Set status to pending)
        Company.objects.create(user=user, name=company_name, location=location, status='pending')

        # 5. Log them in immediately
        login(request, user)
        return redirect('company_intro')  # Show welcome intro on first registration

    # GET: render login page with the register_company screen active
    return render(request, 'auth/login.html', {'screen': 'register_company'})


# =========================================
# 2b. INTRO / WELCOME PAGES (shown once on first registration)
# =========================================

@login_required
def jobseeker_intro_view(request):
    """Welcome intro page shown to job seekers right after they register."""
    if hasattr(request.user, 'company'):
        return redirect('company_dashboard')
    context = {
        'total_jobs': Job.objects.filter(company__user__is_active=True).count(),
        'total_companies': Company.objects.filter(user__is_active=True).count(),
        'total_users': JobSeeker.objects.count(),
        'user_name': request.user.first_name or request.user.username,
    }
    return render(request, 'jobseeker/jobseeker_intro.html', context)


@login_required
def company_intro_view(request):
    """Welcome intro page shown to companies right after they register."""
    try:
        company = request.user.company
    except Exception:
        return redirect('user_dashboard')
    context = {
        'total_jobs': Job.objects.filter(company__user__is_active=True).count(),
        'total_companies': Company.objects.filter(user__is_active=True).count(),
        'total_users': JobSeeker.objects.count(),
        'total_applicants': Application.objects.count(),
        'company_name': company.name,
    }
    return render(request, 'company/company_intro.html', context)


# =========================================
# 3. PROFILE SETUP
# =========================================

@login_required
def user_profile_setup(request):
    if hasattr(request.user, 'company'):
        return redirect('company_dashboard')

    profile, created = JobSeeker.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        profile.phone = request.POST.get('phone')
        profile.skills = request.POST.get('skills')
        profile.linkedin = request.POST.get('linkedin')
        profile.github = request.POST.get('github')
        profile.save()
        return redirect('user_dashboard')

    return render(request, 'jobseeker/user_profile_setup.html', {'user': request.user})


@login_required
def company_profile_setup(request):
    try:
        company = request.user.company
    except:
        return redirect('user_dashboard')

    if request.method == 'POST':
        company.website = request.POST.get('website')
        company.industry = request.POST.get('industry')
        company.city = request.POST.get('city')
        company.country = request.POST.get('country')
        company.address = request.POST.get('address')
        company.founded_year = request.POST.get('founded_year')
        company.description = request.POST.get('description')
        company.location = f"{company.city}, {company.country}"

        if 'logo' in request.FILES:
            company.logo = request.FILES['logo']

        company.save()
        return redirect('company_dashboard')

    return render(request, 'company/company_profile_setup.html', {'user': request.user})


# =========================================
# 4. COMPANY DASHBOARD
# =========================================

# myapp/views.py
@never_cache
@login_required
def company_dashboard(request):
    try:
        company = request.user.company
    except:
        return redirect('user_dashboard')

    active_tab = 'overview'

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'post_job':
            Job.objects.create(
                company=company,
                title=request.POST.get('title'),
                job_type=request.POST.get('job_type'),
                work_mode=request.POST.get('work_mode'),
                experience_years=request.POST.get('experience'),
                vacancies=request.POST.get('vacancies'),
                location=request.POST.get('location'),
                salary=request.POST.get('salary'),
                description=request.POST.get('description'),
                qualifications=request.POST.get('qualifications'),
            )
            messages.success(request, "Job posted successfully!")

        elif action == 'post_social':
            # --- UPDATED: HANDLES THUMBNAIL & COLOR ---
            # Manually get data to support the new fields directly without updating forms.py
            title = request.POST.get('title')
            content = request.POST.get('content')
            text_color = request.POST.get('text_color', '#ffffff')  # Default to white if missing

            # File handling
            image = request.FILES.get('image')
            video = request.FILES.get('video')
            thumbnail = request.FILES.get('thumbnail')  # Capture the new video thumbnail

            # Validation: Ensure at least something is being posted
            if title or content or image or video:
                SocialPost.objects.create(
                    company=company,
                    title=title,
                    content=content,
                    image=image,
                    video=video,
                    thumbnail=thumbnail,
                    text_color=text_color
                )
                messages.success(request, "Posted to Social Feed successfully!")
            else:
                messages.error(request, "Post cannot be empty. Please add text or media.")

        elif action == 'delete_social_post':
            # --- NEW: DELETE SOCIAL POST LOGIC ---
            post_id = request.POST.get('post_id')
            # Ensure the company only deletes their OWN posts
            SocialPost.objects.filter(id=post_id, company=company).delete()
            messages.success(request, "Social post deleted successfully.")

        elif action == 'delete_job':
            Job.objects.filter(id=request.POST.get('job_id'), company=company).delete()
            messages.success(request, "Job deleted.")

        elif action == 'submit_feedback':
            Feedback.objects.create(
                user=request.user,
                name=request.POST.get('name'),
                email=request.POST.get('email'),
                phone=request.POST.get('phone'),
                reason=request.POST.get('reason')
            )
            messages.success(request, "Feedback submitted.")

        elif action == 'update_profile':
            company.name = request.POST.get('company_name')
            company.website = request.POST.get('website')
            company.description = request.POST.get('description')
            company.location = request.POST.get('location')
            if 'logo' in request.FILES:
                company.logo = request.FILES['logo']
            company.save()
            messages.success(request, "Profile updated.")

        elif action == 'verify_security':
            v_username = request.POST.get('verify_username')
            v_password = request.POST.get('verify_password')
            user = authenticate(request, username=v_username, password=v_password)
            if user is not None and user == request.user:
                request.session['security_verified'] = True
                active_tab = 'security_change_password'
            else:
                messages.error(request, "Invalid username or password.", extra_tags='security_error')
                active_tab = 'security_auth'
                
        elif action == 'change_password':
            if not request.session.get('security_verified'):
                messages.error(request, "Please verify your identity first.", extra_tags='security_error')
                active_tab = 'security_auth'
            else:
                new_password = request.POST.get('new_password')
                confirm_password = request.POST.get('confirm_password')
                if new_password and new_password == confirm_password:
                    request.user.set_password(new_password)
                    request.user.save()
                    login(request, request.user) # Re-authenticate to keep session alive
                    messages.success(request, "Password updated successfully!", extra_tags='password_success')
                    request.session['security_verified'] = False
                    active_tab = 'security_change_password'
                else:
                    messages.error(request, "Passwords do not match.", extra_tags='password_error')
                    active_tab = 'security_change_password'

        # Optional: update active_tab for other actions if needed
        if action == 'post_job': active_tab = 'postjob'
        if action == 'post_social': active_tab = 'postsocial'
        if action == 'update_profile': active_tab = 'profile'
        if action == 'submit_feedback': active_tab = 'feedback'

        # If we redirect, state is lost unless we are storing it in session. 
        # But we shouldn't redirect for POSTs where we want to show messages on specific tabs, 
        # OR we can pass it via URL ?tab=xxx. 
        # Since the original code redirects without tab parameter:
        return redirect(f"{reverse('company_dashboard')}?tab={active_tab}")

    # --- FETCH DATA ---
    if request.GET.get('tab'):
        active_tab = request.GET.get('tab')
        
    my_jobs = Job.objects.filter(company=company).order_by('-posted_date')
    received_applications = Application.objects.filter(job__company=company).prefetch_related('attachments').order_by('-date_applied')

    # --- NEW: FETCH COMPANY SOCIAL POSTS ---
    my_posts = SocialPost.objects.filter(company=company).order_by('-created_at')

    # 1. Stats
    total_applicants = received_applications.count()
    total_accepted = received_applications.filter(status='accepted').count()
    active_jobs_count = my_jobs.count()

    # 2. Graph 1 Data: Applicants per Job (Top 5 Jobs)
    target_jobs = my_jobs[:5]
    job_titles = [job.title for job in target_jobs]
    applicants_per_job = [received_applications.filter(job=job).count() for job in target_jobs]

    # 3. Graph 2 Data: Total vs Accepted Trend (Grouped by Month)
    all_apps_data = received_applications.annotate(month=TruncMonth('date_applied')).values('month').annotate(
        c=Count('id')).order_by('month')

    accepted_apps_data = received_applications.filter(status='accepted').annotate(
        month=TruncMonth('date_applied')).values('month').annotate(c=Count('id')).order_by('month')

    all_dict = {item['month']: item['c'] for item in all_apps_data}
    acc_dict = {item['month']: item['c'] for item in accepted_apps_data}

    all_months = sorted(list(set(list(all_dict.keys()) + list(acc_dict.keys()))))

    trend_labels = []
    trend_total = []
    trend_accepted = []

    if all_months:
        for m in all_months:
            if m:
                trend_labels.append(m.strftime('%b'))
                trend_total.append(all_dict.get(m, 0))
                trend_accepted.append(acc_dict.get(m, 0))
    else:
        trend_labels = ["Jan", "Feb", "Mar", "Apr"]
        trend_total = [0, 0, 0, 0]
        trend_accepted = [0, 0, 0, 0]

    context = {
        'company': company,
        'jobs': my_jobs,
        'received_applications': received_applications,
        'active_jobs_count': active_jobs_count,
        'total_applicants': total_applicants,
        'total_accepted': total_accepted,
        'hr_name': request.user.username,
        'contact_email': request.user.email,

        # New Context for Social Posts
        'my_posts': my_posts,

        # Graph Data sent to Template
        'job_titles': job_titles,
        'applicants_per_job': applicants_per_job,
        'trend_labels': trend_labels,
        'trend_total': trend_total,
        'trend_accepted': trend_accepted,
        'display_applications': received_applications.exclude(status='rejected'),
        'active_tab': active_tab,
    }
    return render(request, 'company/company_dashboard.html', context)

# =========================================
# 5. USER DASHBOARD
# =========================================

# myapp/views.py

# myapp/views.py

# myapp/views.py
@never_cache
@login_required
def user_dashboard(request):
    if hasattr(request.user, 'company'):
        return redirect('company_dashboard')

    active_tab = 'dashboard'
    profile, created = JobSeeker.objects.get_or_create(user=request.user)

    # --- CHECK ACTIVE TAB ---
    # Keep the 'search' tab active if ANY search filter is present
    search_params = ['q', 'location', 'job_type', 'work_mode', 'industry']
    if request.GET.get('tab'):
        active_tab = request.GET.get('tab')
    elif any(request.GET.get(param) for param in search_params):
        active_tab = 'search'

    # --- HANDLE POST ACTIONS (Keep your existing POST logic) ---
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'update_profile':
            request.user.first_name = request.POST.get('full_name')
            request.user.email = request.POST.get('email')
            request.user.save()
            for field in ['phone', 'skills', 'linkedin', 'github', 'qualification', 'institution', 'career_option', 'about', 'house_no', 'house_name', 'pincode',
                          'district', 'state', 'country']:
                setattr(profile, field, request.POST.get(field))
            if 'profile_image' in request.FILES:
                profile.profile_image = request.FILES['profile_image']
            profile.save()
            active_tab = 'profile'
            
        elif action == 'verify_security':
            v_username = request.POST.get('verify_username')
            v_password = request.POST.get('verify_password')
            user = authenticate(request, username=v_username, password=v_password)
            if user is not None and user == request.user:
                request.session['security_verified'] = True
                active_tab = 'security_change_password'
            else:
                messages.error(request, "Invalid username or password.", extra_tags='security_error')
                active_tab = 'security_auth'
                
        elif action == 'change_password':
            if not request.session.get('security_verified'):
                messages.error(request, "Please verify your identity first.", extra_tags='security_error')
                active_tab = 'security_auth'
            else:
                new_password = request.POST.get('new_password')
                confirm_password = request.POST.get('confirm_password')
                if new_password and new_password == confirm_password:
                    request.user.set_password(new_password)
                    request.user.save()
                    login(request, request.user) # Re-authenticate to keep session alive
                    messages.success(request, "Password updated successfully!", extra_tags='password_success')
                    request.session['security_verified'] = False
                    active_tab = 'security_change_password'
                else:
                    messages.error(request, "Passwords do not match.", extra_tags='password_error')
                    active_tab = 'security_change_password'

        elif action == 'submit_feedback':
            # Validated Feedback Logic
            name = request.POST.get('name', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            reason = request.POST.get('reason', '').strip()

            if not name or not email or not phone or not reason:
                messages.error(request, "Submission failed: All fields are required.")
            elif "@" not in email or "." not in email:
                messages.error(request, "Please enter a valid email address.")
            elif len(reason) < 10:
                messages.error(request, "Feedback is too short.")
            else:
                Feedback.objects.create(user=request.user, name=name, email=email, phone=phone, reason=reason)
                messages.success(request, "Thank you! Your feedback has been submitted.")
            active_tab = 'feedback'

        elif action == 'delete_application':
            Application.objects.filter(id=request.POST.get('application_id'), applicant=request.user).delete()
            active_tab = 'myjobs'

        elif action == 'add_event':
            evt_id = request.POST.get('event_id')
            if evt_id:
                e = CalendarEvent.objects.get(id=evt_id, user=request.user)
                e.date = request.POST.get('date')
                e.label = request.POST.get('label')
                e.save()
            else:
                CalendarEvent.objects.create(user=request.user, date=request.POST.get('date'),
                                             label=request.POST.get('label'))
            active_tab = 'calendar'

        elif action == 'delete_event':
            CalendarEvent.objects.filter(id=request.POST.get('event_id'), user=request.user).delete()
            active_tab = 'calendar'

        elif action == 'toggle_save':
            job = Job.objects.get(id=request.POST.get('job_id'))
            saved_entry = SavedJob.objects.filter(user=request.user, job=job).first()
            if saved_entry:
                saved_entry.delete()
            else:
                SavedJob.objects.create(user=request.user, job=job)
            active_tab = request.POST.get('current_tab', 'search')

        return redirect(f"{reverse('user_dashboard')}?tab={active_tab}")

    # --- DATA LOADING & SEARCH LOGIC (FIXED) ---

    # 1. JOBS: Start with all ACTIVE jobs
    all_jobs = Job.objects.filter(company__user__is_active=True).order_by('-posted_date')

    # Capture all search inputs
    keyword = request.GET.get('q')
    location_query = request.GET.get('location')
    job_type_query = request.GET.get('job_type')
    work_mode_query = request.GET.get('work_mode')
    industry_query = request.GET.get('industry')

    # Apply Filters
    if keyword:
        all_jobs = all_jobs.filter(title__icontains=keyword)

    if location_query:
        all_jobs = all_jobs.filter(location__icontains=location_query)

    if job_type_query and job_type_query != 'all':
        all_jobs = all_jobs.filter(job_type=job_type_query)

    if work_mode_query and work_mode_query != 'all':
        all_jobs = all_jobs.filter(work_mode=work_mode_query)

    if industry_query and industry_query != 'all':
        all_jobs = all_jobs.filter(industry=industry_query)

    # 2. COMPANIES
    all_companies = Company.objects.filter(user__is_active=True)
    if request.GET.get('company_q'):
        all_companies = all_companies.filter(name__icontains=request.GET.get('company_q'))

    # 3. STATS
    total_companies = Company.objects.filter(user__is_active=True).count()
    total_jobs = Job.objects.filter(company__user__is_active=True).count()

    # User Data
    real_saved_jobs = SavedJob.objects.filter(user=request.user).select_related('job')
    saved_jobs_list = [s.job for s in real_saved_jobs if s.job.company.user.is_active]
    saved_job_ids = set(real_saved_jobs.values_list('job_id', flat=True))
    my_applications = Application.objects.filter(applicant=request.user).order_by('-date_applied')
    applied_job_ids = set(my_applications.values_list('job_id', flat=True))

    # --- GRAPH DATA ---
    app_data = my_applications.annotate(month=TruncMonth('date_applied')).values('month').annotate(
        count=Count('id')).order_by('month')
    g1_labels = [x['month'].strftime('%b') for x in app_data]
    g1_data = [x['count'] for x in app_data]

    if len(g1_data) == 0:
        g1_labels = ["Start", "Now"]
        g1_data = [0, 0]
    elif len(g1_data) == 1:
        g1_labels.insert(0, "Start")
        g1_data.insert(0, 0)

    g2_labels = ["Jan", "Feb", "Mar", "Apr"]
    g2_data = [max(0, total_companies - 5), max(0, total_companies - 2), max(0, total_companies - 1), total_companies]

    g3_labels = ["Jan", "Feb", "Mar", "Apr"]
    g3_data = [max(0, total_jobs - 10), max(0, total_jobs - 5), max(0, total_jobs - 2), total_jobs]

    context = {
        'user': request.user,
        'profile': profile,
        'jobs': all_jobs,
        'my_applications': my_applications,
        'saved_jobs': saved_jobs_list,
        'saved_job_ids': saved_job_ids,
        'applied_job_ids': applied_job_ids,
        'active_tab': active_tab,
        'all_companies': all_companies,
        'total_companies_stat': total_companies,
        'total_jobs_stat': total_jobs,
        'total_saved': len(saved_jobs_list),
        'total_applied': my_applications.count(),
        'total_messages': Message.objects.filter(receiver=request.user, is_read=False).count(),
        'pending_network_requests': Connection.objects.filter(receiver=request.user, status='pending').count(),
        'my_events': CalendarEvent.objects.filter(user=request.user).order_by('date'),
        'formatted_event_dates': [d.strftime('%Y-%m-%d') for d in
                                  CalendarEvent.objects.filter(user=request.user).values_list('date', flat=True)],
        'today': timezone.localdate(),
        'today_event_count': CalendarEvent.objects.filter(user=request.user, date=timezone.localdate()).count(),
        'g1_labels': g1_labels, 'g1_data': g1_data,
        'g2_labels': g2_labels, 'g2_data': g2_data,
        'g3_labels': g3_labels, 'g3_data': g3_data,
    }
    return render(request, 'index.html', context)

# =========================================
# 6. JOB ACTIONS
# =========================================

@login_required
def apply_for_job(request, job_id):
    if hasattr(request.user, 'company'):
        return redirect('user_dashboard')

    job = get_object_or_404(Job, id=job_id)

    # Check if already applied
    if Application.objects.filter(job=job, applicant=request.user).exists():
        return redirect(f"{reverse('user_dashboard')}?tab=search")

    if request.method == 'POST':
        contact_1 = request.POST.get('contact_1')
        contact_2 = request.POST.get('contact_2')

        # Validation: Contact length should be between 10 and 15
        if not (10 <= len(contact_1) <= 15):
            messages.error(request, "Contact 1 must be between 10 and 15 digits.")
            return render(request, 'jobseeker/apply_job.html', {'job': job, 'user': request.user})
        
        if contact_2 and not (10 <= len(contact_2) <= 15):
            messages.error(request, "Contact 2 must be between 10 and 15 digits.")
            return render(request, 'jobseeker/apply_job.html', {'job': job, 'user': request.user})

        application = Application.objects.create(
            job=job,
            applicant=request.user,
            full_name=request.POST.get('full_name'),
            email=request.POST.get('email'),
            contact_1=contact_1,
            contact_2=contact_2,

            house_no=request.POST.get('house_no'),
            house_name=request.POST.get('house_name'),
            pincode=request.POST.get('pincode'),
            district=request.POST.get('district'),
            state=request.POST.get('state'),
            country=request.POST.get('country'),

            experience=request.POST.get('experience'),
            qualification=request.POST.get('qualification'),
            skills=request.POST.get('skills'),
            about_you=request.POST.get('about_you'),

            resume=request.FILES.get('resume'),
            resume_description=request.POST.get('resume_description'),
            # Note: additional_file is still in model for backward compatibility or singular use, 
            # but we'll focus on the new related model for multiple files.
            additional_file=request.FILES.get('additional_file'), 

            status='applied'
        )

        # Handle Multiple Additional Files
        additional_files = request.FILES.getlist('additional_file')
        for f in additional_files:
            ApplicationAttachment.objects.create(
                application=application,
                file=f
            )

        return redirect(f"{reverse('user_dashboard')}?tab=search")

    return render(request, 'jobseeker/apply_job.html', {'job': job, 'user': request.user})


# myapp/views.py

# --- UPDATED: AUTOMATED MESSAGE ON ACCEPTANCE ---
# myapp/views.py (Partial Update)

@login_required
def update_application_status(request, application_id, new_status):
    if not hasattr(request.user, 'company'):
        return redirect('user_dashboard')

    application = get_object_or_404(Application, id=application_id)

    if application.job.company == request.user.company:
        application.status = new_status
        application.save()

        # --- UPDATED AUTOMATED MESSAGE ---
        if new_status == 'accepted':
            msg_content = f"Hello {application.full_name},\n\n" \
                          f"Congratulations! 🎉\n" \
                          f"Your application for {application.job.title} has been accepted by {application.job.company.name}.\n" \
                          f"Our team will contact you soon with further details through your registered email.\n" \
                          f"If you have any questions, feel free to reach out to us anytime.\n\n" \
                          f"Wishing you all the best!\n" \
                          f"{application.job.company.name}"

            Message.objects.create(
                sender=request.user,
                receiver=application.applicant,
                content=msg_content,
                is_read=False
            )

    return redirect('company_dashboard')

# --- UPDATED: CHAT VIEW (Ensures File Upload Works) ---
# myapp/views.py (Replace only the chat_view function)

# myapp/views.py

@login_required
def chat_view(request, partner_id=None):
    user = request.user
    contacts = []

    # 1. GET CONTACTS LIST
    if hasattr(user, 'company'):
        applicants = Application.objects.filter(job__company=user.company).values_list('applicant',
                                                                                       flat=True).distinct()
        contacts = list(User.objects.filter(id__in=applicants))
    else:
        companies = Application.objects.filter(applicant=user).values_list('job__company__user', flat=True).distinct()
        sent_acc = Connection.objects.filter(sender=user, status='accepted').values_list('receiver', flat=True)
        recv_acc = Connection.objects.filter(receiver=user, status='accepted').values_list('sender', flat=True)
        contact_ids = set(list(companies) + list(sent_acc) + list(recv_acc))
        contacts = list(User.objects.filter(id__in=contact_ids))

    # --- HELPER: Prepare Display Info ---
    def prepare_user_display(u):
        if hasattr(u, 'company'):
            u.display_name = u.company.name
            u.profile_pic = u.company.logo
        elif hasattr(u, 'jobseeker'):
            u.display_name = u.first_name if u.first_name else u.username
            u.profile_pic = u.jobseeker.profile_image
        else:
            u.display_name = u.username
            u.profile_pic = None

    for c in contacts:
        prepare_user_display(c)
        # Count unread messages from this contact for the current user
        from .models import Message
        c.unread_count = Message.objects.filter(sender=c, receiver=user, is_read=False).count()

    # 2. LOAD CHAT
    active_partner = None
    messages = []

    if partner_id:
        active_partner = get_object_or_404(User, id=partner_id)
        prepare_user_display(active_partner)

        Message.objects.filter(sender=active_partner, receiver=user).update(is_read=True)

        messages = Message.objects.filter(
            Q(sender=user, receiver=active_partner) |
            Q(sender=active_partner, receiver=user)
        ).order_by('timestamp')

        # 3. HANDLE ACTIONS (SEND / DELETE)
        if request.method == 'POST':
            action = request.POST.get('action')

            # --- DELETE MESSAGE LOGIC ---
            if action == 'delete_message':
                msg_id = request.POST.get('message_id')
                # Ensure user owns the message before deleting
                Message.objects.filter(id=msg_id, sender=user).delete()
                return redirect('chat_with', partner_id=partner_id)

            # --- SEND MESSAGE LOGIC ---
            else:
                content = request.POST.get('content')
                file = request.FILES.get('file')
                if content or file:
                    Message.objects.create(sender=user, receiver=active_partner, content=content, file=file)
                    return redirect('chat_with', partner_id=partner_id)

    return render(request, 'jobseeker/chat.html', {
        'contacts': contacts,
        'messages': messages,
        'active_partner': active_partner,
        'user': user
    })


# =========================================
# 7.5. MY NETWORK (Social Connections)
# =========================================

@login_required
def my_network_view(request):
    if hasattr(request.user, 'company'):
        return redirect('company_dashboard')

    user = request.user
    profile = getattr(user, 'jobseeker', None)

    # Search Logic
    search_query = request.GET.get('q', '').strip()
    search_results = []
    if search_query:
        search_results = User.objects.filter(
            Q(first_name__icontains=search_query) | Q(username__icontains=search_query),
            jobseeker__isnull=False,
            is_active=True
        ).exclude(id=user.id)

    # Suggestions Logic (10 suggestions max. Filter by profile if >10, otherwise just 10)
    base_suggestions = User.objects.filter(jobseeker__isnull=False, is_active=True).exclude(id=user.id)
    sent_req = Connection.objects.filter(sender=user).values_list('receiver_id', flat=True)
    recv_req = Connection.objects.filter(receiver=user).values_list('sender_id', flat=True)
    exclude_ids = list(sent_req) + list(recv_req)
    base_suggestions = base_suggestions.exclude(id__in=exclude_ids)

    if base_suggestions.count() > 10 and profile:
        country_query = profile.country if profile.country else ""
        qual_query = profile.qualification if profile.qualification else ""
        filtered = base_suggestions.filter(
            Q(jobseeker__country__iexact=country_query) |
            Q(jobseeker__qualification__icontains=qual_query)
        ).distinct()
        if filtered.exists():
            suggestions = filtered[:10]
        else:
            suggestions = base_suggestions[:10]
    else:
        suggestions = base_suggestions[:10]

    # Connections Logic
    following = Connection.objects.filter(sender=user).order_by('-created_at')
    followers = Connection.objects.filter(receiver=user, status='accepted').order_by('-created_at')

    # Users who sent me a follow request (pending)
    pending_received = Connection.objects.filter(receiver=user, status='pending').order_by('-created_at')

    # Users I sent a follow request (pending)
    pending_sent = Connection.objects.filter(sender=user, status='pending').order_by('-created_at')

    # Globe Users Logic (Revised for diversity and performance)
    globe_users_queryset = User.objects.filter(
        jobseeker__isnull=False,
        is_active=True,
        jobseeker__country__isnull=False
    ).exclude(jobseeker__country='').exclude(id=user.id).select_related('jobseeker').order_by('?')
    
    total_count = globe_users_queryset.count()
    if total_count <= 30:
        globe_users = list(globe_users_queryset)
    else:
        # Pick up to 100 randomly but try to maintain country diversity
        # Fetch a pool of 300 random candidates to process in memory
        all_candidates = list(globe_users_queryset[:300])
        country_groups = {}
        for u in all_candidates:
            country = (u.jobseeker.country or "Unknown").strip()
            if country not in country_groups:
                country_groups[country] = []
            country_groups[country].append(u)
        
        # Round-robin selection from country groups to ensure diversity
        globe_users = []
        countries = list(country_groups.keys())
        random.shuffle(countries)
        
        idx = 0
        while len(globe_users) < 100 and countries:
            country = countries[idx % len(countries)]
            if country_groups[country]:
                globe_users.append(country_groups[country].pop(0))
            else:
                countries.remove(country)
                if not countries: break
            idx += 1

    context = {
        'search_query': search_query,
        'search_results': search_results,
        'suggestions': suggestions,
        'following': following,
        'followers': followers,
        'pending_received': pending_received,
        'pending_sent': pending_sent,
        'user': user,
        'globe_users': globe_users,
    }
    return render(request, 'jobseeker/my_network.html', context)


@login_required
def connect_user(request, user_id):
    if hasattr(request.user, 'company'):
        return redirect('user_dashboard')
    target_user = get_object_or_404(User, id=user_id)
    if request.user != target_user:
        Connection.objects.get_or_create(sender=request.user, receiver=target_user)
    return redirect(request.META.get('HTTP_REFERER', 'my_network'))


@login_required
def accept_connection(request, conn_id):
    if hasattr(request.user, 'company'):
        return redirect('user_dashboard')
    connection = get_object_or_404(Connection, id=conn_id, receiver=request.user)
    connection.status = 'accepted'
    connection.save()
    return redirect(request.META.get('HTTP_REFERER', 'my_network'))


@login_required
def disconnect_user(request, user_id):
    if hasattr(request.user, 'company'):
        return redirect('user_dashboard')
    target_user = get_object_or_404(User, id=user_id)
    # Only delete the outgoing follow request (Unfollow)
    Connection.objects.filter(sender=request.user, receiver=target_user).delete()
    return redirect(request.META.get('HTTP_REFERER', 'my_network'))

@login_required
def remove_follower(request, user_id):
    if hasattr(request.user, 'company'):
        return redirect('user_dashboard')
    target_user = get_object_or_404(User, id=user_id)
    # Only delete the incoming follow request (Remove Follower)
    Connection.objects.filter(sender=target_user, receiver=request.user).delete()
    return redirect(request.META.get('HTTP_REFERER', 'my_network'))


@login_required
def public_profile_view(request, user_id):
    if hasattr(request.user, 'company'):
        return redirect('user_dashboard')
    
    target_user = get_object_or_404(User, id=user_id, jobseeker__isnull=False)
    profile = getattr(target_user, 'jobseeker', None)
    
    # Check connection status to show appropriate buttons (Follow, Pending, Message)
    connection_status = None
    conn_obj = Connection.objects.filter(
        Q(sender=request.user, receiver=target_user) | 
        Q(sender=target_user, receiver=request.user)
    ).first()

    if conn_obj:
        if conn_obj.status == 'accepted':
            connection_status = 'connected'
        else:
            if conn_obj.sender == request.user:
                connection_status = 'pending_sent'
            else:
                connection_status = 'pending_received'

    context = {
        'target': target_user,
        'profile': profile,
        'connection_status': connection_status,
        'connection_id': conn_obj.id if conn_obj else None,
        'user': request.user,
    }
    return render(request, 'jobseeker/public_profile.html', context)

# =========================================
# 8. ADMIN PANEL
# =========================================
@never_cache
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('user_dashboard')

    # --- NEW: HANDLE POST A NEWS ACTION ---
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'post_news':
            title = request.POST.get('title')
            content = request.POST.get('content')
            if title and content:
                AdminNotice.objects.create(title=title, content=content)
                messages.success(request, "Platform news posted successfully!")
            else:
                messages.error(request, "Both title and content are required.")
            return redirect('admin_dashboard')

        elif action == 'delete_news':
            news_id = request.POST.get('news_id')
            AdminNotice.objects.filter(id=news_id).delete()
            messages.success(request, "News item deleted.")
            return redirect('admin_dashboard')

    # --- 1. BASIC COUNTS ---
    total_seekers = JobSeeker.objects.count()
    total_companies = Company.objects.count()
    total_jobs = Job.objects.count()
    total_feedbacks = Feedback.objects.count()

    # --- 2. CALCULATE GRAPH DATA (Last 6 Months) ---
    today = timezone.now()
    months = []
    job_data = []
    company_data = []
    user_data = []

    for i in range(5, -1, -1):
        date_cursor = today - timedelta(days=i * 30)
        months.append(date_cursor.strftime("%B"))

        j_count = Job.objects.filter(posted_date__year=date_cursor.year, posted_date__month=date_cursor.month).count()
        job_data.append(j_count)

        c_count = User.objects.filter(company__isnull=False, date_joined__year=date_cursor.year,
                                      date_joined__month=date_cursor.month).count()
        company_data.append(c_count)

        s_count = User.objects.filter(jobseeker__isnull=False, date_joined__year=date_cursor.year,
                                      date_joined__month=date_cursor.month).count()
        user_data.append(s_count)

    # --- 3. LISTS ---
    all_seekers = JobSeeker.objects.select_related('user').all().order_by('-id')
    all_companies = Company.objects.select_related('user').all().order_by('-id')
    all_jobs = Job.objects.select_related('company').all().order_by('-posted_date')

    # NEW: Fetch all news for the admin to manage
    all_news = AdminNotice.objects.all().order_by('-created_at')

    seeker_feedbacks = Feedback.objects.filter(user__jobseeker__isnull=False).order_by('-submitted_at')
    company_feedbacks = Feedback.objects.filter(user__company__isnull=False).order_by('-submitted_at')
    recent_users = User.objects.all().order_by('-date_joined')[:5]

    context = {
        'total_seekers': total_seekers,
        'total_companies': total_companies,
        'total_jobs': total_jobs,
        'total_feedbacks': total_feedbacks,

        # --- GRAPH DATA ---
        'graph_labels': months,
        'job_graph_data': job_data,
        'company_graph_data': company_data,
        'user_graph_data': user_data,

        'all_seekers': all_seekers,
        'all_companies': all_companies,
        'all_jobs': all_jobs,
        'all_news': all_news,  # Added to context
        'seeker_feedbacks': seeker_feedbacks,
        'company_feedbacks': company_feedbacks,
        'recent_users': recent_users,
    }
    return render(request, 'admin/admin.html', context)

# --- NEW VIEW FOR VERIFYING USERS/COMPANIES ---
# Add this to urls.py if not already there: path('portal-admin/verify/<int:user_id>/<str:action>/', views.verify_entity, name='verify_entity'),
# Add this function to your views.py (or replace the existing one)

# In views.py, replace the duplicate functions with this ONE function:



@login_required
def admin_view_details(request, user_id):
    if not request.user.is_superuser:
        return redirect('login')

    target_user = get_object_or_404(User, id=user_id)
    context = {'target_user': target_user}

    if hasattr(target_user, 'company'):
        context['profile'] = target_user.company
        context['type'] = 'company'
    elif hasattr(target_user, 'jobseeker'):
        context['profile'] = target_user.jobseeker
        context['type'] = 'jobseeker'

    return render(request, 'admin/admin_view_details.html', context)





# --- ADMIN FEEDBACK SECTION ---


@login_required
def admin_feedback_home(request):
    if not request.user.is_superuser:
        return redirect('login')
    return render(request, 'admin/admin_feedback_home.html')


@login_required
def admin_feedback_list(request, user_type):
    if not request.user.is_superuser:
        return redirect('login')

    # Filter feedback based on user type
    if user_type == 'company':
        feedbacks = Feedback.objects.filter(user__company__isnull=False).order_by('-submitted_at')
        title = "Company Feedback"
    else:
        feedbacks = Feedback.objects.filter(user__jobseeker__isnull=False).order_by('-submitted_at')
        title = "Job Seeker Feedback"

    return render(request, 'admin/admin_feedback_list.html', {'feedbacks': feedbacks, 'title': title})


# Place this at the bottom of views.py

# Place this in myapp/views.py

@login_required
def verify_entity(request, user_id, action):
    if not request.user.is_superuser:
        return redirect('login')

    user = get_object_or_404(User, id=user_id)
    tab = request.GET.get('tab', '')

    # Prevent admins from manipulating other admins or themselves
    if user.is_superuser or user == request.user:
        messages.error(request, "Cannot modify superuser accounts or yourself.")
        url = reverse('admin_dashboard')
        return redirect(f"{url}?tab={tab}" if tab else url)

    if action == 'accept':
        # Enable login
        user.is_active = True
        user.save()

        # If Company exists, update status to 'Active' (Matches your Display)
        if hasattr(user, 'company'):
            user.company.status = 'Active'
            user.company.save()

        messages.success(request, f"User {user.username} access restored.")

    elif action == 'reject':
        # Disable login
        user.is_active = False
        user.save()

        # If Company exists, mark Restricted
        if hasattr(user, 'company'):
            user.company.status = 'Restricted'
            user.company.save()

        messages.warning(request, f"User {user.username} has been restricted.")

    url = reverse('admin_dashboard')
    return redirect(f"{url}?tab={tab}" if tab else url)


@login_required
def verify_job(request, job_id, action):
    if not request.user.is_superuser:
        return redirect('login')

    job = get_object_or_404(Job, id=job_id)
    tab = request.GET.get('tab', '')

    if action == 'reject':
        job.delete()
        messages.warning(request, "Job removed successfully.")
    elif action == 'accept':
        # Logic if you want to approve jobs later
        messages.success(request, "Job accepted.")

    url = reverse('admin_dashboard')
    return redirect(f"{url}?tab={tab}" if tab else url)


# --- Place this at the bottom of myapp/views.py ---

@login_required
def delete_feedback(request, feedback_id):
    # Security check: Only Admin can delete
    if not request.user.is_superuser:
        return redirect('login')

    feedback = get_object_or_404(Feedback, id=feedback_id)
    feedback.delete()
    messages.success(request, "Feedback deleted successfully.")

    return redirect('admin_dashboard')
# --- ADD TO THE BOTTOM OF views.py ---

def about_page(request):
    return render(request, 'about.html')

# In myapp/views.py, update this function:

# --- SOCIAL PAGE (UPDATED) ---
# In myapp/views.py

def social_page(request):
    tab = request.GET.get('tab', 'all')

    posts = []
    admin_news = []

    # 1. Platform News Tab
    if tab == 'news':
        admin_news = AdminNotice.objects.all()

    # 2. Followed Tab
    elif tab == 'followed' and request.user.is_authenticated:
        # LOGIC: Only show companies where the User account is ACTIVE
        following_companies = Company.objects.filter(followers__user=request.user, user__is_active=True)
        posts = SocialPost.objects.filter(company__in=following_companies).order_by('-created_at')

    # 3. All Posts Tab (Default)
    else:
        # LOGIC: Only show posts if the company's User account is ACTIVE
        posts = SocialPost.objects.filter(company__user__is_active=True).order_by('-created_at')

    # Sidebar: Only show companies with ACTIVE User accounts
    trending_companies = Company.objects.filter(user__is_active=True).annotate(
        followers_count=Count('followers')).order_by('?')[:5]

    # Check following status
    following_ids = []
    if request.user.is_authenticated:
        following_ids = list(Follow.objects.filter(user=request.user).values_list('company_id', flat=True))

    context = {
        'posts': posts,
        'admin_news': admin_news,
        'active_tab': tab,
        'trending_companies': trending_companies,
        'following_ids': following_ids
    }
    return render(request, 'jobseeker/social.html', context)


# --- NEW: TOGGLE FOLLOW ---
@login_required
def toggle_follow(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    follow_instance = Follow.objects.filter(user=request.user, company=company)

    if follow_instance.exists():
        follow_instance.delete()  # Unfollow
        messages.info(request, f"Unfollowed {company.name}")
    else:
        Follow.objects.create(user=request.user, company=company)  # Follow
        messages.success(request, f"Now following {company.name}")

    return redirect(request.META.get('HTTP_REFERER', 'social_page'))


# --- NEW: POST DETAIL ---
def post_detail(request, post_id):
    post = get_object_or_404(SocialPost, id=post_id)
    return render(request, 'jobseeker/post_detail.html', {'post': post})


# --- NEW: ALL COMPANIES LIST ---
# In myapp/views.py

def company_list_view(request):
    # LOGIC: Only show companies where the User account is ACTIVE
    companies = Company.objects.filter(user__is_active=True)

    following_ids = []
    if request.user.is_authenticated:
        following_ids = list(Follow.objects.filter(user=request.user).values_list('company_id', flat=True))

    return render(request, 'company/company_list.html', {'companies': companies, 'following_ids': following_ids})


@never_cache
@login_required
def resume_builder(request):
    # 1. Get or Create a Resume Object
    resume_id = request.GET.get('id')
    if resume_id:
        resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    else:
        profile = getattr(request.user, 'jobseeker', None)
        resume = Resume.objects.create(
            user=request.user,
            full_name=request.user.first_name or request.user.username,
            email=request.user.email,
            phone=profile.phone if (profile and profile.phone) else '',
            location=f"{profile.district or ''}, {profile.state or ''}".strip(', ') if profile else ''
        )
        return redirect(f"{request.path}?id={resume.id}")

    active_step = '1'

    # 2. Handle Form Submissions
    if request.method == 'POST':
        action = request.POST.get('action')

        # --- STEP 1: PERSONAL DETAILS ---
        if action == 'save_personal':
            resume.title = request.POST.get('resume_title')

            # Integrity Error Fix
            r_type = request.POST.get('resume_type')
            if r_type:
                resume.resume_type = r_type

            resume.full_name = request.POST.get('full_name')
            resume.email = request.POST.get('email')
            resume.phone = request.POST.get('phone')
            resume.location = request.POST.get('location')
            resume.linkedin_url = request.POST.get('linkedin_url')
            resume.github_url = request.POST.get('github_url')
            resume.summary = request.POST.get('summary')

            # --- NEW: Save Profile Image ---
            if 'profile_image' in request.FILES:
                resume.profile_image = request.FILES['profile_image']

            resume.save()
            messages.success(request, "Personal details saved.")
            # Redirect to avoid resubmission on refresh
            return redirect(f"{request.path}?id={resume.id}&step=3")

        # --- STEP 3: EDUCATION ---
        elif action == 'add_education':
            ResumeEducation.objects.create(
                resume=resume,
                degree=request.POST.get('degree'),
                institution=request.POST.get('institution'),
                passing_year=request.POST.get('passing_year'),
                percentage_cgpa=request.POST.get('percentage_cgpa')
            )
            return redirect(f"{request.path}?id={resume.id}&step=3")

        elif action == 'delete_education':
            ResumeEducation.objects.filter(id=request.POST.get('item_id'), resume=resume).delete()
            return redirect(f"{request.path}?id={resume.id}&step=3")

        # --- STEP 4: SKILLS ---
        elif action == 'add_skill':
            ResumeSkill.objects.create(
                resume=resume,
                name=request.POST.get('skill_name'),
                category=request.POST.get('skill_category')
            )
            return redirect(f"{request.path}?id={resume.id}&step=4")

        elif action == 'delete_skill':
            ResumeSkill.objects.filter(id=request.POST.get('item_id'), resume=resume).delete()
            return redirect(f"{request.path}?id={resume.id}&step=4")

        # --- STEP 5: EXPERIENCE ---
        elif action == 'add_experience':
            is_current = request.POST.get('is_current') == 'on'
            ResumeExperience.objects.create(
                resume=resume,
                company=request.POST.get('company'),
                role=request.POST.get('role'),
                start_date=request.POST.get('start_date'),
                end_date=None if is_current else request.POST.get('end_date'),
                is_current=is_current,
                description=request.POST.get('description')
            )
            return redirect(f"{request.path}?id={resume.id}&step=5")

        elif action == 'delete_experience':
            ResumeExperience.objects.filter(id=request.POST.get('item_id'), resume=resume).delete()
            return redirect(f"{request.path}?id={resume.id}&step=5")

        # --- STEP 6: PROJECTS ---
        elif action == 'add_project':
            ResumeProject.objects.create(
                resume=resume,
                title=request.POST.get('title'),
                technologies=request.POST.get('technologies'),
                link=request.POST.get('link'),
                description=request.POST.get('description')
            )
            return redirect(f"{request.path}?id={resume.id}&step=6")

        elif action == 'delete_project':
            ResumeProject.objects.filter(id=request.POST.get('item_id'), resume=resume).delete()
            return redirect(f"{request.path}?id={resume.id}&step=6")

        # --- STEP 8: TEMPLATE SELECTION (THIS IS THE FIX) ---
        elif action == 'save_template':
            resume.template_style = request.POST.get('template_style')
            resume.theme_color = request.POST.get('theme_color')
            resume.is_dark_mode = request.POST.get('is_dark_mode') == 'on'
            resume.save()
            messages.success(request, "Template settings updated!")

            # THE FIX: Redirect instead of setting active_step
            return redirect(f"{request.path}?id={resume.id}&step=8")

    context = {
        'resume': resume,
        'active_step': request.GET.get('step', active_step),
        'educations': resume.educations.all(),
        'experiences': resume.experiences.all(),
        'projects': resume.projects.all(),
        'skills': resume.skills.all(),
        'certificates': resume.certificates.all(),
    }
    return render(request, 'jobseeker/resume_builder.html', context)


# --- NEW FUNCTION: PDF GENERATION VIEW ---
@login_required
def view_resume_pdf(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)

    context = {
        'resume': resume,
        'educations': resume.educations.all(),
        'experiences': resume.experiences.all(),
        'projects': resume.projects.all(),
        'skills': resume.skills.all(),
        # MEDIA_ROOT is required for WeasyPrint to find local images
        'MEDIA_URL': settings.MEDIA_URL,
        'MEDIA_ROOT': settings.MEDIA_ROOT,
    }

    # Render the HTML template specifically designed for PDF
    html_string = render_to_string('jobseeker/resume_pdf_template.html', context)

    # Check if this is a download request
    if request.GET.get('download') == 'true':
        # Generate PDF
        pdf_file = weasyprint.HTML(string=html_string, base_url=request.build_absolute_uri()).write_pdf()

        # Return PDF as attachment
        response = HttpResponse(pdf_file, content_type='application/pdf')
        filename = f"{resume.full_name.replace(' ', '_')}_Resume.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    else:
        # Just display the HTML (Perfect alignment preview)
        return HttpResponse(html_string)