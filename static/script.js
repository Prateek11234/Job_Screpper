// API Base URL
const API_BASE = '';

// DOM Elements
const scrapeForm = document.getElementById('scrapeForm');
const searchForm = document.getElementById('searchForm');
const jobsContainer = document.getElementById('jobsContainer');
const loading = document.getElementById('loading');
const totalJobsEl = document.getElementById('totalJobs');
const clearBtn = document.getElementById('clearBtn');
const viewButtons = document.querySelectorAll('.view-btn');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadAllJobs();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    scrapeForm.addEventListener('submit', handleScrape);
    searchForm.addEventListener('submit', handleSearch);
    clearBtn.addEventListener('click', handleClear);
    
    viewButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const view = btn.dataset.view;
            switchView(view);
        });
    });
}

// Switch View
function switchView(view) {
    viewButtons.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.view === view);
    });
    
    jobsContainer.className = `jobs-container ${view}-view`;
}

// Handle Scrape
async function handleScrape(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const data = {
        query: formData.get('query'),
        location: formData.get('location'),
        max_results: parseInt(formData.get('max_results')) || 20
    };
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE}/api/scrape`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayJobs(result.jobs);
            loadStats();
            showNotification('Jobs scraped successfully!', 'success');
        } else {
            showNotification(result.error || 'Failed to scrape jobs', 'error');
        }
    } catch (error) {
        showNotification('Error connecting to server', 'error');
        console.error('Error:', error);
    } finally {
        hideLoading();
    }
}

// Handle Search
async function handleSearch(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const data = {
        query: formData.get('query'),
        n_results: 20
    };
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE}/api/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayJobs(result.jobs);
            showNotification(`Found ${result.count} jobs`, 'success');
        } else {
            showNotification(result.error || 'Failed to search jobs', 'error');
        }
    } catch (error) {
        showNotification('Error connecting to server', 'error');
        console.error('Error:', error);
    } finally {
        hideLoading();
    }
}

// Load All Jobs
async function loadAllJobs() {
    try {
        const response = await fetch(`${API_BASE}/api/jobs?limit=100`);
        const result = await response.json();
        
        if (result.success && result.jobs.length > 0) {
            displayJobs(result.jobs);
        }
    } catch (error) {
        console.error('Error loading jobs:', error);
    }
}

// Load Stats
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/api/stats`);
        const result = await response.json();
        
        if (result.success) {
            totalJobsEl.textContent = result.stats.total_jobs || 0;
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Handle Clear
async function handleClear() {
    if (!confirm('Are you sure you want to clear all jobs from the database?')) {
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE}/api/clear`, {
            method: 'POST'
        });
        
        const result = await response.json();
        
        if (result.success) {
            jobsContainer.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-search"></i>
                    <p>No jobs found. Start by scraping jobs or searching the database.</p>
                </div>
            `;
            loadStats();
            showNotification('Database cleared successfully', 'success');
        } else {
            showNotification(result.error || 'Failed to clear database', 'error');
        }
    } catch (error) {
        showNotification('Error connecting to server', 'error');
        console.error('Error:', error);
    } finally {
        hideLoading();
    }
}

// Display Jobs
function displayJobs(jobs) {
    if (!jobs || jobs.length === 0) {
        jobsContainer.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-search"></i>
                <p>No jobs found. Try a different search query.</p>
            </div>
        `;
        return;
    }
    
    jobsContainer.innerHTML = jobs.map(job => createJobCard(job)).join('');
}

// Create Job Card
function createJobCard(job) {
    const salary = job.salary || 'Not disclosed';
    const experience = job.experience || 'Not specified';
    const location = job.location || 'Location not specified';
    const description = job.description || 'No description available';
    
    return `
        <div class="job-card">
            <div class="job-header">
                <div>
                    <h3 class="job-title">${escapeHtml(job.title)}</h3>
                    <p class="job-company">${escapeHtml(job.company)}</p>
                </div>
                <span class="job-source">${escapeHtml(job.source)}</span>
            </div>
            
            <div class="job-details">
                <div class="job-detail">
                    <i class="fas fa-map-marker-alt"></i>
                    <span>${escapeHtml(location)}</span>
                </div>
                <div class="job-detail">
                    <i class="fas fa-dollar-sign"></i>
                    <span>${escapeHtml(salary)}</span>
                </div>
                <div class="job-detail">
                    <i class="fas fa-briefcase"></i>
                    <span>${escapeHtml(experience)}</span>
                </div>
            </div>
            
            <p class="job-description">${escapeHtml(description)}</p>
            
            <div class="job-footer">
                <a href="${job.link}" target="_blank" class="job-link">
                    View Job <i class="fas fa-external-link-alt"></i>
                </a>
                <small style="color: var(--text-secondary);">
                    ${formatDate(job.scraped_at)}
                </small>
            </div>
        </div>
    `;
}

// Utility Functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
    });
}

function showLoading() {
    loading.classList.remove('hidden');
}

function hideLoading() {
    loading.classList.add('hidden');
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#6366f1'};
        color: white;
        padding: 15px 25px;
        border-radius: 10px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        animation: slideIn 0.3s ease;
        font-weight: 500;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

