from django.db import models
from django.contrib.auth.models import User


# =========================================
# 1. JOB SEEKER MODEL (User Profile)
# =========================================
class JobSeeker(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True, null=True)
    skills = models.TextField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    github = models.URLField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='user_profiles/', blank=True, null=True)

    # Address & Details
    qualification = models.CharField(max_length=200, blank=True, null=True)
    institution = models.CharField(max_length=200, blank=True, null=True)
    career_option = models.CharField(max_length=200, blank=True, null=True)
    about = models.TextField(blank=True, null=True)
    house_no = models.CharField(max_length=50, blank=True, null=True)
    house_name = models.CharField(max_length=100, blank=True, null=True)
    pincode = models.CharField(max_length=20, blank=True, null=True)
    district = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.user.username


# =========================================
# 2. COMPANY MODEL
# =========================================
class Company(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    industry = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True, null=True)
    founded_year = models.CharField(max_length=4, blank=True)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    location = models.CharField(max_length=200)
    status = models.CharField(max_length=20, default='pending')

    def __str__(self):
        return self.name


# =========================================
# 3. JOB MODEL
# =========================================
class Job(models.Model):
    JOB_TYPES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('internship', 'Internship'),
        ('contract', 'Contract'),
    ]
    WORK_MODES = [
        ('onsite', 'On-site'),
        ('remote', 'Remote'),
        ('hybrid', 'Hybrid'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    job_type = models.CharField(max_length=20, choices=JOB_TYPES, default='full_time')
    work_mode = models.CharField(max_length=20, choices=WORK_MODES, default='onsite')
    vacancies = models.IntegerField(default=1)
    experience_years = models.CharField(max_length=100, default="Not Specified")
    location = models.CharField(max_length=100)
    salary = models.CharField(max_length=100)
    description = models.TextField()
    qualifications = models.TextField(blank=True, null=True)
    benefits = models.TextField(blank=True, null=True)
    posted_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# =========================================
# 4. APPLICATION MODEL
# =========================================
class Application(models.Model):
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('interview', 'Interview'),
        ('rejected', 'Rejected'),
        ('accepted', 'Accepted'),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    applicant = models.ForeignKey(User, on_delete=models.CASCADE)
    date_applied = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')

    # Detailed Fields
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    contact_1 = models.CharField(max_length=20)
    contact_2 = models.CharField(max_length=20, blank=True, null=True)
    house_no = models.CharField(max_length=50)
    house_name = models.CharField(max_length=100)
    pincode = models.CharField(max_length=20)
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    experience = models.TextField()
    qualification = models.TextField()
    skills = models.TextField(blank=True, null=True)
    about_you = models.TextField(blank=True, null=True)
    resume = models.FileField(upload_to='resumes/')
    resume_description = models.CharField(max_length=255, blank=True)
    additional_file = models.FileField(upload_to='resumes_extra/', blank=True, null=True)

    def __str__(self):
        return f"{self.full_name} -> {self.job.title}"


class ApplicationAttachment(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='resumes_extra/')
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Attachment for {self.application.full_name} ({self.file.name})"


# =========================================
# 5. GENERAL MODELS (Feedback, Message, Calendar)
# =========================================
class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    reason = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.reason[:20]}"


class Message(models.Model):
    sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    content = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to='chat_files/', blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"From {self.sender} to {self.receiver}"


class CalendarEvent(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    label = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.label} - {self.date}"


class SavedJob(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'job')


# =========================================
# 6. SOCIAL & COMMUNITY MODELS
# =========================================
class SocialPost(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    title = models.CharField(max_length=200, blank=True, null=True)
    content = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='social_images/', blank=True, null=True)
    video = models.FileField(upload_to='social_videos/', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='video_thumbnails/', blank=True, null=True)
    text_color = models.CharField(max_length=7, default='#ffffff')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title or "No Title"


class Follow(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'company')

    def __str__(self):
        return f"{self.user.username} follows {self.company.name}"


class Connection(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_connections')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_connections')
    status = models.CharField(max_length=20, choices=[('pending', 'Pending'), ('accepted', 'Accepted')], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('sender', 'receiver')

    def __str__(self):
        return f"{self.sender.username} -> {self.receiver.username} ({self.status})"


class AdminNotice(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


# =========================================
# 7. RESUME BUILDER MODELS
# =========================================
class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    title = models.CharField(max_length=100, default="My Resume")
    resume_type = models.CharField(max_length=20, choices=[('Fresher', 'Fresher'), ('Professional', 'Professional')],
                                   default='Fresher')

    # Personal Details
    full_name = models.CharField(max_length=200, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)
    github_url = models.URLField(blank=True, null=True)
    summary = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='resume_photos/', blank=True, null=True)

    # Template Settings
    TEMPLATE_CHOICES = [
        ('simple', 'Simple'),
        ('professional', 'Professional (Sidebar)'),
        ('modern', 'Modern (Header)'),
        ('creative', 'Creative (Banner)'),
    ]
    template_style = models.CharField(max_length=20, choices=TEMPLATE_CHOICES, default='simple')
    theme_color = models.CharField(max_length=10, default='#3b82f6')
    is_dark_mode = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class ResumeEducation(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='educations')
    degree = models.CharField(max_length=200)
    institution = models.CharField(max_length=200)
    passing_year = models.CharField(max_length=10)
    percentage_cgpa = models.CharField(max_length=20)


class ResumeExperience(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='experiences')
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True, null=True)


class ResumeProject(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    description = models.TextField()
    technologies = models.CharField(max_length=200)
    link = models.URLField(blank=True, null=True)


class ResumeSkill(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='skills')
    SKILL_TYPE_CHOICES = [
        ('Technical', 'Technical'),
        ('Soft', 'Soft Skills'),
        ('Tool', 'Tools & Tech'),
    ]
    category = models.CharField(max_length=20, choices=SKILL_TYPE_CHOICES, default='Technical')
    name = models.CharField(max_length=100)


class ResumeCertificate(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='certificates')
    title = models.CharField(max_length=200)
    issuer = models.CharField(max_length=200)
    date = models.DateField(blank=True, null=True)