// Load user data from localStorage or use defaults
function loadUserData() {
    const savedUserData = localStorage.getItem('userData');
    if (savedUserData) {
        try {
            return JSON.parse(savedUserData);
        } catch (e) {
            console.error('Error parsing user data:', e);
        }
    }
    return null;
}

// Get user data with defaults
function getUserData() {
    const savedData = loadUserData();
    if (savedData) {
        return {
            name: savedData.name || "John Doe",
            initials: savedData.initials || "JD",
            email: savedData.email || "john.doe@example.com",
            phone: savedData.phone ? (savedData.countryCode ? savedData.countryCode + " " + savedData.phone : savedData.phone) : "+1 (555) 123-4567",
            location: savedData.location || "New York, NY",
            role: savedData.role || savedData.jobTitle || "Senior Developer",
            bio: savedData.summary || savedData.bio || "Passionate developer with 5+ years of experience in web technologies. Looking for challenging opportunities in innovative companies.",
            skills: savedData.skills || ["JavaScript", "React", "Node.js", "Python", "AWS", "Docker"],
            resumeUrl: savedData.resumeUrl || "#",
            profilePicture: savedData.profilePicture || null,
            industry: savedData.industry || "Information Technology",
            portfolioLink: savedData.portfolioLink || ""
        };
    }
    // Default data
    return {
        name: "John Doe",
        initials: "JD",
        email: "john.doe@example.com",
        phone: "+1 (555) 123-4567",
        location: "New York, NY",
        role: "Senior Developer",
        bio: "Passionate developer with 5+ years of experience in web technologies. Looking for challenging opportunities in innovative companies.",
        skills: ["JavaScript", "React", "Node.js", "Python", "AWS", "Docker"],
        resumeUrl: "#"
    };
}

// Common data and functions for all pages
const dashboardData = {
    user: getUserData(),
    stats: {
        appliedJobs: 56,
        interviewsScheduled: 14,
        newMessages: 8,
        offers: 8,
        rejected: 22,
        savedJobs: 34,
        companiesApplied: 42
    },
    jobs: [
        {
            id: 1,
            title: "UX Designer",
            company: "Spotify",
            location: "London, UK (Remote)",
            salary: "$165,000 – $174,000",
            type: "FULL-TIME",
            status: "applied",
            dateApplied: "2023-10-15",
            description: "Design user experiences for Spotify's mobile and web applications.",
            requirements: ["5+ years UX design experience", "Portfolio of work", "Figma proficiency"],
            saved: true
        },
        {
            id: 2,
            title: "Product Designer",
            company: "Google",
            location: "San Francisco, CA",
            salary: "$162,000 – $183,000",
            type: "FULL-TIME",
            status: "interview",
            dateApplied: "2023-10-10",
            interviewDate: "2023-10-25",
            saved: true
        },
        {
            id: 3,
            title: "Frontend Developer",
            company: "Meta",
            location: "New York, NY (Remote)",
            salary: "$160,000 – $192,000",
            type: "FULL-TIME",
            status: "review",
            dateApplied: "2023-10-05",
            saved: false
        },
        {
            id: 4,
            title: "UI Designer",
            company: "Amazon",
            location: "Toronto, Canada",
            salary: "$172,000 – $185,000",
            type: "FULL-TIME",
            status: "offer",
            dateApplied: "2023-09-28",
            saved: false
        },
        {
            id: 5,
            title: "Full Stack Developer",
            company: "Microsoft",
            location: "Seattle, WA",
            salary: "$150,000 – $180,000",
            type: "FULL-TIME",
            status: "rejected",
            dateApplied: "2023-09-20",
            saved: true
        }
    ],
    messages: [
        {
            id: 1,
            sender: "Google Recruiter",
            senderInitials: "GR",
            subject: "Interview Invitation - Product Designer",
            message: "We were impressed with your portfolio and would like to invite you for an interview...",
            timestamp: "2 hours ago",
            read: false
        },
        {
            id: 2,
            sender: "Spotify HR",
            senderInitials: "SH",
            subject: "Application Update",
            message: "Your application has been moved to the next round of review...",
            timestamp: "1 day ago",
            read: true
        },
        {
            id: 3,
            sender: "Amazon Hiring",
            senderInitials: "AH",
            subject: "Job Offer - UI Designer",
            message: "Congratulations! We are pleased to offer you the position of UI Designer...",
            timestamp: "2 days ago",
            read: true
        }
    ],
    companies: [
        {
            id: 1,
            name: "Google",
            industry: "Technology",
            jobs: 245,
            location: "Mountain View, CA",
            logo: "G"
        },
        {
            id: 2,
            name: "Amazon",
            industry: "E-commerce",
            jobs: 189,
            location: "Seattle, WA",
            logo: "A"
        },
        {
            id: 3,
            name: "Microsoft",
            industry: "Technology",
            jobs: 167,
            location: "Redmond, WA",
            logo: "M"
        },
        {
            id: 4,
            name: "Spotify",
            industry: "Entertainment",
            jobs: 89,
            location: "Stockholm, Sweden",
            logo: "S"
        },
        {
            id: 5,
            name: "Meta",
            industry: "Social Media",
            jobs: 156,
            location: "Menlo Park, CA",
            logo: "M"
        },
        {
            id: 6,
            name: "Netflix",
            industry: "Entertainment",
            jobs: 78,
            location: "Los Gatos, CA",
            logo: "N"
        }
    ],
    chartData: {
        labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        applied: [20, 35, 40, 30, 45, 50, 55, 60, 65, 56, 50, 45],
        interviews: [5, 8, 10, 12, 15, 18, 20, 18, 16, 14, 12, 10],
        offers: [1, 2, 3, 2, 4, 3, 5, 4, 6, 5, 4, 3]
    }
};

// Common functions
function showNotification(type, title, message) {
    const notificationContainer = document.getElementById('notification-container') || createNotificationContainer();
    
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    
    let icon = 'info-circle';
    if (type === 'success') icon = 'check-circle';
    if (type === 'warning') icon = 'exclamation-circle';
    
    notification.innerHTML = `
        <div class="notification-icon">
            <i class="fas fa-${icon}"></i>
        </div>
        <div class="notification-content">
            <div class="notification-title">${title}</div>
            <div class="notification-message">${message}</div>
        </div>
        <button class="notification-close">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    notificationContainer.appendChild(notification);
    
    const closeBtn = notification.querySelector('.notification-close');
    closeBtn.addEventListener('click', () => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    });
    
    setTimeout(() => notification.classList.add('show'), 10);
    
    setTimeout(() => {
        if (notification.parentNode) {
            notification.classList.remove('show');
            setTimeout(() => {
                if (notification.parentNode) notification.remove();
            }, 300);
        }
    }, 5000);
}

function createNotificationContainer() {
    const container = document.createElement('div');
    container.id = 'notification-container';
    document.body.appendChild(container);
    return container;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
    });
}

function getStatusClass(status) {
    const statusMap = {
        'applied': 'status-applied',
        'review': 'status-review',
        'interview': 'status-interview',
        'offer': 'status-offer',
        'rejected': 'status-rejected'
    };
    return statusMap[status] || 'status-applied';
}

function getStatusText(status) {
    const statusMap = {
        'applied': 'Applied',
        'review': 'Under Review',
        'interview': 'Interview',
        'offer': 'Offer Received',
        'rejected': 'Not Selected'
    };
    return statusMap[status] || 'Applied';
}

// Update user data across all pages
function updateUserData() {
    // Reload user data
    dashboardData.user = getUserData();
    
    // Update all user-related elements on the page
    const userName = document.getElementById('user-name');
    const userAvatar = document.getElementById('user-avatar');
    const profileName = document.getElementById('profile-name');
    const profileTitle = document.getElementById('profile-title');
    const profileLocation = document.getElementById('profile-location');
    const profileBio = document.getElementById('profile-bio');
    const profileEmail = document.getElementById('profile-email');
    const profilePhone = document.getElementById('profile-phone');
    const profileAvatarLarge = document.querySelector('.profile-avatar-large');
    
    if (userName) userName.textContent = dashboardData.user.name;
    if (userAvatar) {
        userAvatar.textContent = dashboardData.user.initials;
        // Update avatar with profile picture if available
        if (dashboardData.user.profilePicture) {
            userAvatar.style.backgroundImage = `url(${dashboardData.user.profilePicture})`;
            userAvatar.style.backgroundSize = 'cover';
            userAvatar.style.backgroundPosition = 'center';
            userAvatar.textContent = '';
        }
    }
    
    if (profileName) profileName.textContent = dashboardData.user.name;
    if (profileTitle) profileTitle.textContent = dashboardData.user.role;
    if (profileLocation) profileLocation.textContent = dashboardData.user.location;
    if (profileBio) profileBio.textContent = dashboardData.user.bio;
    if (profileEmail) profileEmail.textContent = dashboardData.user.email;
    if (profilePhone) profilePhone.textContent = dashboardData.user.phone;
    
    // Update portfolio link
    const profilePortfolioLink = document.getElementById('profile-portfolio-link');
    if (profilePortfolioLink && dashboardData.user.portfolioLink) {
        profilePortfolioLink.href = dashboardData.user.portfolioLink;
        profilePortfolioLink.textContent = dashboardData.user.portfolioLink.replace(/^https?:\/\//, '').replace(/^www\./, '');
    } else if (profilePortfolioLink && !dashboardData.user.portfolioLink) {
        profilePortfolioLink.textContent = 'Not provided';
        profilePortfolioLink.href = '#';
        profilePortfolioLink.style.color = 'var(--secondary)';
        profilePortfolioLink.style.pointerEvents = 'none';
    }
    if (profileAvatarLarge) {
        if (dashboardData.user.profilePicture) {
            profileAvatarLarge.style.backgroundImage = `url(${dashboardData.user.profilePicture})`;
            profileAvatarLarge.style.backgroundSize = 'cover';
            profileAvatarLarge.style.backgroundPosition = 'center';
            profileAvatarLarge.textContent = '';
        } else {
            profileAvatarLarge.textContent = dashboardData.user.initials;
        }
    }
    
    // Update page subtitle with user's name
    const pageSubtitle = document.querySelector('.page-subtitle');
    if (pageSubtitle && pageSubtitle.textContent.includes('Welcome back')) {
        const firstName = dashboardData.user.name.split(' ')[0];
        pageSubtitle.textContent = `Welcome back, ${firstName}! Here's what's happening with your job search.`;
    }
}

// Check authentication
function checkAuthentication() {
    const isLoggedIn = localStorage.getItem('isLoggedIn');
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';
    
    // Don't redirect if already on login page
    if (currentPage === 'login.html') {
        return;
    }
    
    // Redirect to login if not authenticated
    if (!isLoggedIn || isLoggedIn !== 'true') {
        window.location.href = 'login.html';
        return false;
    }
    
    return true;
}

// Initialize dashboard common elements
function initCommonElements() {
    // Check authentication first (except on login page)
    if (!checkAuthentication()) {
        return;
    }
    
    // Update user data
    updateUserData();
    
    // Set active nav link based on current page
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href === currentPage || (currentPage === '' && href === 'index.html')) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
    
    // Add event listener to user avatar for profile navigation
    const avatar = document.querySelector('.user-avatar');
    if (avatar) {
        avatar.addEventListener('click', () => {
            window.location.href = 'profile.html';
        });
    }
    
    // Add notification container if not exists
    if (!document.getElementById('notification-container')) {
        createNotificationContainer();
    }
    
    // Initialize user menu
    initUserMenu();
}

// Logout function
function logout() {
    if (confirm('Are you sure you want to logout?')) {
        localStorage.removeItem('isLoggedIn');
        window.location.href = 'login.html';
    }
}

// Toggle user menu
function toggleUserMenu() {
    const dropdown = document.getElementById('user-menu-dropdown');
    if (dropdown) {
        dropdown.classList.toggle('show');
    }
}

// Initialize user menu on pages
function initUserMenu() {
    const userProfile = document.querySelector('.user-profile');
    if (userProfile && !document.getElementById('user-menu-dropdown')) {
        // Check if menu already exists
        const existingMenu = userProfile.querySelector('.user-menu');
        if (!existingMenu) {
            // Create user menu HTML
            const userMenuHTML = `
                <div class="user-menu">
                    <button class="user-menu-btn" id="user-menu-btn" onclick="toggleUserMenu()">
                        <i class="fas fa-chevron-down"></i>
                    </button>
                    <div class="user-menu-dropdown" id="user-menu-dropdown">
                        <a href="profile.html" class="user-menu-item">
                            <i class="fas fa-user"></i> View Profile
                        </a>
                        <a href="#" class="user-menu-item" onclick="logout(); return false;">
                            <i class="fas fa-sign-out-alt"></i> Logout
                        </a>
                    </div>
                </div>
            `;
            userProfile.insertAdjacentHTML('beforeend', userMenuHTML);
        }
    }
    
    // Close user menu when clicking outside
    document.addEventListener('click', function(event) {
        const userMenu = document.querySelector('.user-menu');
        const dropdown = document.getElementById('user-menu-dropdown');
        if (userMenu && dropdown && !userMenu.contains(event.target)) {
            dropdown.classList.remove('show');
        }
    });
    
    // Add CSS for user menu if not already added
    if (!document.getElementById('user-menu-styles')) {
        const style = document.createElement('style');
        style.id = 'user-menu-styles';
        style.textContent = `
            .user-menu {
                position: relative;
                margin-left: 10px;
            }
            .user-menu-btn {
                background: none;
                border: none;
                color: var(--secondary, #666);
                cursor: pointer;
                padding: 5px 10px;
                border-radius: 5px;
                transition: all 0.3s;
                font-size: 14px;
            }
            .user-menu-btn:hover {
                background-color: rgba(0, 0, 0, 0.05);
                color: var(--primary, #4a6bff);
            }
            .user-menu-dropdown {
                position: absolute;
                top: 100%;
                right: 0;
                margin-top: 10px;
                background: white;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
                min-width: 180px;
                opacity: 0;
                visibility: hidden;
                transform: translateY(-10px);
                transition: all 0.3s;
                z-index: 1000;
                overflow: hidden;
            }
            .user-menu-dropdown.show {
                opacity: 1;
                visibility: visible;
                transform: translateY(0);
            }
            .user-menu-item {
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 12px 20px;
                color: var(--dark, #333);
                text-decoration: none;
                transition: all 0.2s;
                border-bottom: 1px solid #f0f0f0;
            }
            .user-menu-item:last-child {
                border-bottom: none;
            }
            .user-menu-item:hover {
                background-color: #f8f9fa;
                color: var(--primary, #4a6bff);
            }
            .user-menu-item i {
                width: 18px;
                text-align: center;
            }
            .user-profile {
                display: flex;
                align-items: center;
                gap: 15px;
                position: relative;
            }
        `;
        document.head.appendChild(style);
    }
}

// Saved jobs persistence functions
function loadSavedJobsFromStorage() {
    const savedJobsData = localStorage.getItem('savedJobs');
    if (savedJobsData) {
        try {
            return JSON.parse(savedJobsData);
        } catch (e) {
            console.error('Error loading saved jobs from storage:', e);
            return [];
        }
    }
    return [];
}

function saveSavedJobsToStorage(savedJobs) {
    localStorage.setItem('savedJobs', JSON.stringify(savedJobs));
}

function syncJobSavedStatus() {
    // Load saved jobs from localStorage
    const savedJobs = loadSavedJobsFromStorage();

    // Update dashboardData.jobs based on saved jobs
    dashboardData.jobs.forEach(job => {
        const savedJob = savedJobs.find(sj => sj.id === job.id);
        if (savedJob) {
            job.saved = true;
            job.applied = savedJob.applied;
            job.dateSaved = savedJob.dateSaved;
            job.deadline = savedJob.deadline;
        }
    });
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    syncJobSavedStatus(); // Sync saved status before initializing
    initCommonElements();
});