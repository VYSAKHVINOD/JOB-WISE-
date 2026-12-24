from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    # --- AUTHENTICATION ---
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('index.html', RedirectView.as_view(url='/dashboard/', permanent=False)),

    # --- REGISTRATION ---
    path('register-user/', views.register_user, name='register_user'),
    path('register-company/', views.register_company, name='register_company'),

    # --- WELCOME INTRO PAGES (shown once after first registration) ---
    path('welcome/jobseeker/', views.jobseeker_intro_view, name='jobseeker_intro'),
    path('welcome/company/', views.company_intro_view, name='company_intro'),

    # --- SETUP ---
    path('company-profile-setup/', views.company_profile_setup, name='company_profile_setup'),
    path('user-profile-setup/', views.user_profile_setup, name='user_profile_setup'),

    # --- DASHBOARDS ---
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('company/', views.company_dashboard, name='company_dashboard'),

    # --- APPLICATION ACTIONS ---
    path('apply/<int:job_id>/', views.apply_for_job, name='apply_for_job'),
    path('application/<int:application_id>/update/<str:new_status>/', views.update_application_status,
         name='update_status'),

    # --- MY NETWORK ---
    path('my-network/', views.my_network_view, name='my_network'),
    path('connect/<int:user_id>/', views.connect_user, name='connect_user'),
    path('accept-connection/<int:conn_id>/', views.accept_connection, name='accept_connection'),
    path('disconnect/<int:user_id>/', views.disconnect_user, name='disconnect_user'),
    path('remove-follower/<int:user_id>/', views.remove_follower, name='remove_follower'),
    path('profile/<int:user_id>/', views.public_profile_view, name='public_profile'),

    # --- CHAT ---
    path('chat/', views.chat_view, name='chat_home'),
    path('chat/<int:partner_id>/', views.chat_view, name='chat_with'),

    # ============================================================
    # --- ADMIN PANEL URLS ---
    # ============================================================
    path('custom-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('custom-admin/view/<int:user_id>/', views.admin_view_details, name='admin_view_details'),

    # 1. Verify Users & Companies
    path('custom-admin/verify-entity/<int:user_id>/<str:action>/', views.verify_entity, name='verify_entity'),

    # 2. Verify Jobs (THIS WAS MISSING causing the error)
    path('custom-admin/verify-job/<int:job_id>/<str:action>/', views.verify_job, name='verify_job'),

    # 3. Feedbacks
    path('custom-admin/feedback/', views.admin_feedback_home, name='admin_feedback_home'),
    path('custom-admin/feedback/<str:user_type>/', views.admin_feedback_list, name='admin_feedback_list'),
    # Add these lines inside urlpatterns = [ ... ]
    path('about/', views.about_page, name='about_page'),
    path('social/', views.social_page, name='social_page'),

    path('resume-builder/', views.resume_builder, name='resume_builder'),

]