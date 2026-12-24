from django.contrib import admin
from .models import (
    JobSeeker, Company, Job, Application, ApplicationAttachment, 
    Feedback, Message, CalendarEvent, SavedJob, SocialPost, 
    Follow, Connection, AdminNotice, Resume, ResumeEducation, 
    ResumeExperience, ResumeProject, ResumeSkill, ResumeCertificate
)

# --- 1. USER PROFILES ---
@admin.register(JobSeeker)
class JobSeekerAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'qualification', 'state')
    search_fields = ('user__username', 'phone', 'skills')

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'industry', 'city', 'status')
    list_filter = ('status', 'industry')
    search_fields = ('name', 'city')

# --- 2. JOB & APPLICATIONS ---
@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'job_type', 'vacancies', 'posted_date')
    list_filter = ('job_type', 'work_mode')
    search_fields = ('title', 'company__name')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'job', 'status', 'date_applied')
    list_filter = ('status',)
    search_fields = ('full_name', 'email', 'job__title')

@admin.register(ApplicationAttachment)
class ApplicationAttachmentAdmin(admin.ModelAdmin):
    list_display = ('application', 'file')

# --- 3. COMMUNICATION & SOCIAL ---
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'timestamp', 'is_read')
    search_fields = ('content',)

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'submitted_at')
    readonly_fields = ('submitted_at',)

@admin.register(SocialPost)
class SocialPostAdmin(admin.ModelAdmin):
    list_display = ('company', 'title', 'created_at')
    search_fields = ('title', 'content')

@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ('user', 'company', 'created_at')

@admin.register(Connection)
class ConnectionAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'status', 'created_at')
    list_filter = ('status',)

@admin.register(AdminNotice)
class AdminNoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')

@admin.register(CalendarEvent)
class CalendarEventAdmin(admin.ModelAdmin):
    list_display = ('user', 'label', 'date')
    list_filter = ('date',)

@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'saved_at')

# --- 4. RESUME BUILDER ---
@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'resume_type', 'template_style', 'updated_at')
    list_filter = ('resume_type', 'template_style')

admin.site.register(ResumeEducation)
admin.site.register(ResumeExperience)
admin.site.register(ResumeProject)
admin.site.register(ResumeSkill)
admin.site.register(ResumeCertificate)