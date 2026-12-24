from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from myapp import views

urlpatterns = [
    # --- 1. ADMIN SECTION ---
    path('portal-admin/', admin.site.urls),
    path('custom-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('custom-admin/view/<int:user_id>/', views.admin_view_details, name='admin_view_details'),

    # Verify User/Company/Job
    path('custom-admin/verify-entity/<int:user_id>/<str:action>/', views.verify_entity, name='verify_entity'),
    path('custom-admin/verify-job/<int:job_id>/<str:action>/', views.verify_job, name='verify_job'),

    # Admin Feedback & Delete
    path('custom-admin/feedback/', views.admin_feedback_home, name='admin_feedback_home'),
    path('custom-admin/feedback/<str:user_type>/', views.admin_feedback_list, name='admin_feedback_list'),
    path('custom-admin/feedback/delete/<int:feedback_id>/', views.delete_feedback, name='delete_feedback'),

    # --- 2. NEW PAGES (Fixes NoReverseMatch Errors) ---
    path('about/', views.about_page, name='about_page'),
    path('social/', views.social_page, name='social_page'),

    # --- 3. AUTHENTICATION ---
    path('', views.login_view, name='login'),  # Homepage
    path('logout/', views.logout_view, name='logout'),
    path('register-user/', views.register_user, name='register_user'),
    path('register-company/', views.register_company, name='register_company'),

    # --- WELCOME INTRO PAGES (shown once after first registration) ---
    path('welcome/jobseeker/', views.jobseeker_intro_view, name='jobseeker_intro'),
    path('welcome/company/', views.company_intro_view, name='company_intro'),

    # --- 4. PROFILE SETUP ---
    path('user-profile-setup/', views.user_profile_setup, name='user_profile_setup'),
    path('company-profile-setup/', views.company_profile_setup, name='company_profile_setup'),

    # --- 5. DASHBOARDS ---
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('company-dashboard/', views.company_dashboard, name='company_dashboard'),

    # --- 6. JOB & APPLICATIONS ---
    path('apply/<int:job_id>/', views.apply_for_job, name='apply_for_job'),
    path('application/status/<int:application_id>/<str:new_status>/', views.update_application_status,
         name='update_application_status'),

    # --- 7. MY NETWORK ---
    path('my-network/', views.my_network_view, name='my_network'),
    path('connect/<int:user_id>/', views.connect_user, name='connect_user'),
    path('accept-connection/<int:conn_id>/', views.accept_connection, name='accept_connection'),
    path('disconnect/<int:user_id>/', views.disconnect_user, name='disconnect_user'),
    path('remove-follower/<int:user_id>/', views.remove_follower, name='remove_follower'),
    path('profile/<int:user_id>/', views.public_profile_view, name='public_profile'),

    # --- 7. CHAT SYSTEM ---
    path('chat/', views.chat_view, name='chat_home'),
    path('chat/<int:partner_id>/', views.chat_view, name='chat_with'),

    # Social & Company Routes
    path('social/follow/<int:company_id>/', views.toggle_follow, name='toggle_follow'),
    path('social/post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('companies/', views.company_list_view, name='company_list'),

    # --- RESUME BUILDER (Add this line here) ---
    path('resume-builder/', views.resume_builder, name='resume_builder'),

    # --- NEW: View & Download Resume PDF ---
    path('resume/view/<int:resume_id>/', views.view_resume_pdf, name='view_resume_pdf'),
]

# --- MEDIA HANDLING ---
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)