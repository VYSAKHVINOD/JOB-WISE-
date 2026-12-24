from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from myapp.models import JobSeeker, Company, Job

class Command(BaseCommand):
    help = 'Seeds clean sample demo data (Admin, Company, JobSeeker, Jobs) for development and testing'

    def handle(self, *args, **options):
        self.stdout.write("Seeding sample demo data...")

        # 1. Admin Superuser
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'is_staff': True, 'is_superuser': True}
        )
        if created:
            admin_user.set_password('Admin@123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Created admin user: admin / Admin@123"))
        else:
            self.stdout.write("Admin user already exists.")

        # 2. Demo Company User & Profile
        comp_user, created = User.objects.get_or_create(
            username='techcorp',
            defaults={'email': 'contact@techcorp.demo', 'first_name': 'TechCorp'}
        )
        if created:
            comp_user.set_password('Demo@123')
            comp_user.save()
            self.stdout.write(self.style.SUCCESS("Created company user: techcorp / Demo@123"))

        company, _ = Company.objects.get_or_create(
            user=comp_user,
            defaults={
                'name': 'TechCorp Solutions',
                'industry': 'Information Technology',
                'city': 'New York',
                'country': 'United States',
                'location': 'New York, USA',
                'website': 'https://example.com',
                'description': 'Leading provider of enterprise software solutions and cloud infrastructure.',
                'status': 'approved'
            }
        )

        # 3. Demo Jobs
        job1, _ = Job.objects.get_or_create(
            company=company,
            title='Full Stack Python Developer',
            defaults={
                'job_type': 'full_time',
                'work_mode': 'hybrid',
                'vacancies': 2,
                'experience_years': '2-4 Years',
                'location': 'New York, USA',
                'salary': '$80,000 - $100,000 / year',
                'description': 'We are looking for an experienced Python / Django developer to join our growing engineering team.',
                'qualifications': 'Bachelor in Computer Science or equivalent experience. Strong proficiency in Django, REST APIs, and SQL.',
                'benefits': 'Health insurance, 401(k) matching, flexible working hours.'
            }
        )

        job2, _ = Job.objects.get_or_create(
            company=company,
            title='Frontend UI/UX Engineer',
            defaults={
                'job_type': 'full_time',
                'work_mode': 'remote',
                'vacancies': 1,
                'experience_years': '1-3 Years',
                'location': 'Remote',
                'salary': '$70,000 - $90,000 / year',
                'description': 'Join us to design and build stunning, responsive user interfaces and web applications.',
                'qualifications': 'Experience with HTML5, CSS3, modern JavaScript, and UI design principles.',
                'benefits': 'Remote work stipend, flexible PTO, continuous learning allowance.'
            }
        )

        # 4. Demo JobSeeker User & Profile
        seeker_user, created = User.objects.get_or_create(
            username='john_seeker',
            defaults={'email': 'john.seeker@example.com', 'first_name': 'John Doe'}
        )
        if created:
            seeker_user.set_password('Demo@123')
            seeker_user.save()
            self.stdout.write(self.style.SUCCESS("Created jobseeker user: john_seeker / Demo@123"))

        JobSeeker.objects.get_or_create(
            user=seeker_user,
            defaults={
                'phone': '+1 555-0199',
                'skills': 'Python, Django, PostgreSQL, JavaScript, HTML/CSS, Git',
                'qualification': 'B.Tech in Computer Science',
                'institution': 'State Technical University',
                'career_option': 'Full Stack Developer',
                'about': 'Passionate software developer interested in web development, clean code, and scalable architecture.',
                'house_no': '123',
                'house_name': 'Greenfield Heights',
                'pincode': '10001',
                'district': 'Manhattan',
                'state': 'New York',
                'country': 'United States'
            }
        )

        self.stdout.write(self.style.SUCCESS("\nSuccessfully seeded sample demo data!"))
