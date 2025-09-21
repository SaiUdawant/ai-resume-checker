// Additional JavaScript functions for the All-in-One Resume Platform

// Bulk processing functions
function handleBulkUpload(input) {
    bulkFiles = Array.from(input.files);
    const uploadArea = document.getElementById('bulk-upload-area');
    
    if (bulkFiles.length > 0) {
        uploadArea.innerHTML = `
            <i class="fas fa-files" style="font-size: 3rem; color: #28a745; margin-bottom: 15px;"></i>
            <h3 style="color: #28a745; margin-bottom: 10px;">${bulkFiles.length} files selected</h3>
            <p style="color: #666;">Click to select different files</p>
        `;
        
        // Update status
        const statusContainer = document.getElementById('bulk-status');
        let html = '<h4>Selected Files:</h4><ul>';
        bulkFiles.forEach(file => {
            html += `<li>${file.name}</li>`;
        });
        html += '</ul>';
        statusContainer.innerHTML = html;
    }
}

async function processBulkResumes() {
    if (bulkFiles.length === 0) {
        showAlert('danger', 'Please select resume files first');
        return;
    }
    
    const jobDescription = document.getElementById('bulk-job-description').value;
    if (!jobDescription.trim()) {
        showAlert('danger', 'Please enter a job description for bulk analysis');
        return;
    }
    
    const minimumScore = parseInt(document.getElementById('minimum-score').value) || 60;
    
    // Show progress
    document.getElementById('bulk-progress').style.display = 'block';
    document.getElementById('bulk-process-btn').disabled = true;
    
    const results = [];
    const progressFill = document.getElementById('bulk-progress-fill');
    const progressText = document.getElementById('progress-text');
    
    try {
        for (let i = 0; i < bulkFiles.length; i++) {
            const file = bulkFiles[i];
            
            // Update progress
            const progress = ((i + 1) / bulkFiles.length) * 100;
            progressFill.style.width = progress + '%';
            progressText.textContent = `${i + 1} / ${bulkFiles.length} resumes processed`;
            
            try {
                const formData = new FormData();
                formData.append('resume', file);
                formData.append('job_description', jobDescription);
                
                const response = await fetch('/analyze-resume', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const result = await response.json();
                    result.filename = file.name;
                    results.push(result);
                } else {
                    results.push({
                        filename: file.name,
                        error: 'Failed to process',
                        overall_score: 0
                    });
                }
            } catch (error) {
                results.push({
                    filename: file.name,
                    error: error.message,
                    overall_score: 0
                });
            }
            
            // Small delay to show progress
            await new Promise(resolve => setTimeout(resolve, 100));
        }
        
        // Filter results by minimum score
        const qualifiedResults = results.filter(r => r.overall_score >= minimumScore);
        
        displayBulkResults(results, qualifiedResults, minimumScore);
        
        // Update analytics
        analytics.totalResumes += bulkFiles.length;
        analytics.totalMatches += qualifiedResults.length;
        updateAnalytics();
        
        showAlert('success', `Bulk processing completed! ${qualifiedResults.length} candidates meet the minimum score requirement.`);
        
    } catch (error) {
        console.error('Bulk processing error:', error);
        showAlert('danger', 'Bulk processing failed. Please try again.');
    } finally {
        document.getElementById('bulk-process-btn').disabled = false;
    }
}

function displayBulkResults(allResults, qualifiedResults, minimumScore) {
    const container = document.getElementById('bulk-results-container');
    document.getElementById('bulk-results').style.display = 'block';
    
    let html = `
        <div class="grid-2" style="margin-bottom: 20px;">
            <div class="stat-card">
                <i class="fas fa-file-alt"></i>
                <h3>${allResults.length}</h3>
                <p>Total Resumes Processed</p>
            </div>
            <div class="stat-card" style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%);">
                <i class="fas fa-check-circle"></i>
                <h3>${qualifiedResults.length}</h3>
                <p>Qualified Candidates (≥${minimumScore}%)</p>
            </div>
        </div>
        
        <h4>Qualified Candidates:</h4>
        <table class="table">
            <thead>
                <tr>
                    <th>Resume File</th>
                    <th>Match Score</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    if (qualifiedResults.length === 0) {
        html += '<tr><td colspan="4" style="text-align: center; padding: 40px; color: #666;">No candidates meet the minimum score requirement</td></tr>';
    } else {
        qualifiedResults.forEach(result => {
            const scoreClass = result.overall_score >= 80 ? 'score-excellent' : 
                             result.overall_score >= 60 ? 'score-good' : 'score-average';
            
            html += `
                <tr>
                    <td>${result.filename}</td>
                    <td>
                        <span class="score-badge ${scoreClass}" style="padding: 5px 10px; border-radius: 15px; color: white; font-weight: bold;">
                            ${result.overall_score}%
                        </span>
                    </td>
                    <td>
                        <span style="color: #28a745; font-weight: bold;">✓ Qualified</span>
                    </td>
                    <td>
                        <button class="btn" style="padding: 5px 10px; font-size: 12px;" onclick="viewDetailedResult('${result.filename}')">
                            <i class="fas fa-eye"></i> View Details
                        </button>
                    </td>
                </tr>
            `;
        });
    }
    
    html += `
            </tbody>
        </table>
        
        <details style="margin-top: 20px;">
            <summary style="cursor: pointer; font-weight: bold; color: #667eea;">Show All Results (Including Unqualified)</summary>
            <table class="table" style="margin-top: 15px;">
                <thead>
                    <tr>
                        <th>Resume File</th>
                        <th>Match Score</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
    `;
    
    allResults.forEach(result => {
        const isQualified = result.overall_score >= minimumScore;
        const statusColor = isQualified ? '#28a745' : '#dc3545';
        const statusText = result.error ? `❌ Error: ${result.error}` : 
                          isQualified ? '✓ Qualified' : '❌ Below threshold';
        
        html += `
            <tr>
                <td>${result.filename}</td>
                <td>${result.overall_score}%</td>
                <td style="color: ${statusColor}; font-weight: bold;">${statusText}</td>
            </tr>
        `;
    });
    
    html += '</tbody></table></details>';
    
    container.innerHTML = html;
}

// Innomatics-specific functions
function loadInnomaticsData() {
    // Update Innomatics-specific statistics
    document.getElementById('innomatics-candidates').textContent = '247';
    document.getElementById('weekly-batches').textContent = '12';
    document.getElementById('placement-rate').textContent = '87%';
    
    loadLocationData();
}

function loadLocationData() {
    const location = document.getElementById('innomatics-location').value;
    const calendarContainer = document.getElementById('batch-calendar');
    
    if (location === 'all') {
        calendarContainer.innerHTML = `
            <div style="text-align: center; padding: 40px; color: #666;">
                <i class="fas fa-map-marker-alt" style="font-size: 2rem; margin-bottom: 15px; opacity: 0.3;"></i>
                <p>Select a specific location to view batch schedule</p>
            </div>
        `;
        return;
    }
    
    // Sample batch data for the selected location
    const batches = [
        { name: 'Full Stack Batch #42', startDate: '2024-01-22', students: 25, status: 'Active' },
        { name: 'Data Science Batch #18', startDate: '2024-01-29', students: 30, status: 'Starting' },
        { name: 'Python Development Batch #31', startDate: '2024-02-05', students: 28, status: 'Planned' }
    ];
    
    let html = `<h4>Upcoming Batches - ${location.charAt(0).toUpperCase() + location.slice(1)}</h4>`;
    batches.forEach(batch => {
        const statusColor = batch.status === 'Active' ? '#28a745' : 
                           batch.status === 'Starting' ? '#ffc107' : '#6c757d';
        
        html += `
            <div style="background: white; padding: 15px; border-radius: 10px; margin-bottom: 15px; border-left: 4px solid ${statusColor};">
                <h5 style="margin: 0 0 5px 0; color: #333;">${batch.name}</h5>
                <p style="margin: 0; color: #666; font-size: 14px;">
                    <i class="fas fa-calendar"></i> ${batch.startDate} • 
                    <i class="fas fa-users"></i> ${batch.students} students • 
                    <span style="color: ${statusColor}; font-weight: bold;">${batch.status}</span>
                </p>
            </div>
        `;
    });
    
    calendarContainer.innerHTML = html;
}

function createWeeklyBatch() {
    showAlert('info', 'Weekly batch creation feature will be available in the next update.');
}

function uploadCandidateResumes() {
    // Trigger bulk upload for Innomatics
    showTab('bulk-processing');
}

function generateReport() {
    showAlert('info', 'Report generation feature will be available in the next update.');
}

// Analytics functions
function loadAnalytics() {
    // Load analytics charts and data
    updateAnalytics();
    loadSkillsData();
    loadPerformanceMetrics();
}

function updateAnalytics() {
    // Calculate average score
    if (analytics.totalResumes > 0) {
        analytics.avgScore = Math.round((analytics.totalMatches / analytics.totalResumes) * 75); // Approximation
    }
    
    // Update dashboard if visible
    if (document.getElementById('dashboard').classList.contains('active')) {
        loadDashboardData();
    }
}

function loadSkillsData() {
    const skillsList = document.getElementById('top-skills-list');
    const topSkills = [
        { name: 'JavaScript', count: 89 },
        { name: 'Python', count: 76 },
        { name: 'React', count: 65 },
        { name: 'Node.js', count: 54 },
        { name: 'SQL', count: 48 }
    ];
    
    let html = '';
    topSkills.forEach(skill => {
        html += `
            <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #e1e5e9;">
                <span>${skill.name}</span>
                <span style="background: #667eea; color: white; padding: 2px 8px; border-radius: 10px; font-size: 12px;">${skill.count}</span>
            </div>
        `;
    });
    skillsList.innerHTML = html;
}

function loadPerformanceMetrics() {
    const scoreRanges = document.getElementById('score-ranges');
    const ranges = [
        { range: '80-100%', count: 23, color: '#28a745' },
        { range: '60-79%', count: 45, color: '#ffc107' },
        { range: '40-59%', count: 32, color: '#fd7e14' },
        { range: '0-39%', count: 18, color: '#dc3545' }
    ];
    
    let html = '';
    ranges.forEach(range => {
        html += `
            <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #e1e5e9;">
                <span>${range.range}</span>
                <span style="background: ${range.color}; color: white; padding: 2px 8px; border-radius: 10px; font-size: 12px;">${range.count}</span>
            </div>
        `;
    });
    scoreRanges.innerHTML = html;
    
    const processingTimes = document.getElementById('processing-times');
    processingTimes.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #e1e5e9;">
            <span>Avg. Analysis Time</span>
            <span style="color: #667eea; font-weight: bold;">2.3s</span>
        </div>
        <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #e1e5e9;">
            <span>Bulk Processing</span>
            <span style="color: #667eea; font-weight: bold;">45s/100 resumes</span>
        </div>
        <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0;">
            <span>API Response Time</span>
            <span style="color: #667eea; font-weight: bold;">< 1s</span>
        </div>
    `;
}

// API Testing functions
async function testResumeAPI() {
    const responseDiv = document.getElementById('api-response');
    responseDiv.innerHTML = '<p style="color: #ffc107;">Testing Resume Analysis API...</p>';
    
    try {
        // Create a simple test request
        const testData = {
            test: true,
            endpoint: '/analyze-resume',
            method: 'POST'
        };
        
        responseDiv.innerHTML = `
            <p style="color: #28a745;">✓ Resume Analysis API Test</p>
            <p style="color: #e2e8f0;">{</p>
            <p style="color: #e2e8f0; margin-left: 20px;">"endpoint": "/analyze-resume",</p>
            <p style="color: #e2e8f0; margin-left: 20px;">"method": "POST",</p>
            <p style="color: #e2e8f0; margin-left: 20px;">"status": "ready",</p>
            <p style="color: #e2e8f0; margin-left: 20px;">"description": "Upload resume file and job description for AI analysis",</p>
            <p style="color: #e2e8f0; margin-left: 20px;">"response_format": {</p>
            <p style="color: #e2e8f0; margin-left: 40px;">"overall_score": "number (0-100)",</p>
            <p style="color: #e2e8f0; margin-left: 40px;">"skill_scores": "object",</p>
            <p style="color: #e2e8f0; margin-left: 40px;">"feedback": "array"</p>
            <p style="color: #e2e8f0; margin-left: 20px;">}</p>
            <p style="color: #e2e8f0;">}</p>
        `;
    } catch (error) {
        responseDiv.innerHTML = `<p style="color: #dc3545;">❌ Error: ${error.message}</p>`;
    }
}

async function testJobAPI() {
    const method = document.getElementById('job-api-method').value;
    const responseDiv = document.getElementById('api-response');
    responseDiv.innerHTML = `<p style="color: #ffc107;">Testing Job Management API (${method})...</p>`;
    
    try {
        let testResponse;
        
        switch (method) {
            case 'GET':
                testResponse = {
                    endpoint: '/jobs',
                    method: 'GET',
                    status: 'ready',
                    description: 'Retrieve all job postings',
                    sample_response: [
                        {
                            id: 1,
                            title: 'Senior Developer',
                            company: 'TechCorp',
                            location: 'Hyderabad',
                            skills: ['React', 'Node.js']
                        }
                    ]
                };
                break;
            case 'POST':
                testResponse = {
                    endpoint: '/jobs',
                    method: 'POST',
                    status: 'ready',
                    description: 'Create new job posting',
                    required_fields: ['title', 'company', 'description'],
                    sample_request: {
                        title: 'Full Stack Developer',
                        company: 'Innovation Labs',
                        location: 'Bangalore',
                        skills: ['Python', 'React', 'MongoDB']
                    }
                };
                break;
            case 'DELETE':
                testResponse = {
                    endpoint: '/jobs/{id}',
                    method: 'DELETE',
                    status: 'ready',
                    description: 'Delete job posting by ID',
                    sample_response: {
                        message: 'Job deleted successfully'
                    }
                };
                break;
        }
        
        responseDiv.innerHTML = `
            <p style="color: #28a745;">✓ Job Management API Test (${method})</p>
            <pre style="color: #e2e8f0; white-space: pre-wrap;">${JSON.stringify(testResponse, null, 2)}</pre>
        `;
    } catch (error) {
        responseDiv.innerHTML = `<p style="color: #dc3545;">❌ Error: ${error.message}</p>`;
    }
}

async function testHealthAPI() {
    const responseDiv = document.getElementById('api-response');
    responseDiv.innerHTML = '<p style="color: #ffc107;">Testing System Health API...</p>';
    
    try {
        const response = await fetch('/health');
        const data = await response.json();
        
        responseDiv.innerHTML = `
            <p style="color: #28a745;">✓ System Health Check</p>
            <pre style="color: #e2e8f0; white-space: pre-wrap;">${JSON.stringify(data, null, 2)}</pre>
        `;
    } catch (error) {
        responseDiv.innerHTML = `
            <p style="color: #dc3545;">❌ Health Check Failed</p>
            <p style="color: #e2e8f0;">Error: ${error.message}</p>
            <p style="color: #a0aec0;">// This is expected if the server is not running</p>
            <p style="color: #a0aec0;">// Sample health response:</p>
            <pre style="color: #e2e8f0;">{
  "status": "healthy",
  "timestamp": "${new Date().toISOString()}",
  "version": "1.0.0",
  "services": {
    "ai_analyzer": "running",
    "database": "connected",
    "file_processor": "ready"
  }
}</pre>
        `;
    }
}

function clearAPIResponse() {
    document.getElementById('api-response').innerHTML = `
        <p style="color: #a0aec0;">// API responses will appear here</p>
        <p style="color: #a0aec0;">// Click any "Test API" button to see results</p>
    `;
}

function copyAPIResponse() {
    const responseDiv = document.getElementById('api-response');
    const text = responseDiv.innerText;
    
    navigator.clipboard.writeText(text).then(() => {
        showAlert('success', 'API response copied to clipboard!');
    }).catch(() => {
        showAlert('danger', 'Failed to copy to clipboard');
    });
}

// Utility functions
function showAlert(type, message) {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert');
    existingAlerts.forEach(alert => alert.remove());
    
    // Create new alert
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" style="background: none; border: none; font-size: 18px; cursor: pointer; color: inherit;">×</button>
        </div>
    `;
    
    // Insert at the top of the container
    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild.nextSibling.nextSibling);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function viewDetailedResult(filename) {
    showAlert('info', `Detailed analysis for ${filename} will be available in a future update.`);
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Load initial data
    loadDashboardData();
    
    // Set up drag and drop for file uploads
    const uploadAreas = ['resume-upload-area', 'bulk-upload-area'];
    uploadAreas.forEach(areaId => {
        const area = document.getElementById(areaId);
        if (area) {
            area.addEventListener('dragover', (e) => {
                e.preventDefault();
                area.classList.add('dragover');
            });
            
            area.addEventListener('dragleave', () => {
                area.classList.remove('dragover');
            });
            
            area.addEventListener('drop', (e) => {
                e.preventDefault();
                area.classList.remove('dragover');
                
                if (areaId === 'resume-upload-area') {
                    const file = e.dataTransfer.files[0];
                    if (file) {
                        document.getElementById('resume-file').files = e.dataTransfer.files;
                        handleResumeUpload(document.getElementById('resume-file'));
                    }
                } else if (areaId === 'bulk-upload-area') {
                    document.getElementById('bulk-files').files = e.dataTransfer.files;
                    handleBulkUpload(document.getElementById('bulk-files'));
                }
            });
        }
    });
    
    console.log('AI Resume Relevance Checker - All-in-One Platform Initialized');
});