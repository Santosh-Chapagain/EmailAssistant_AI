// EmailBot Web UI JavaScript

// DOM Elements
const emailForm = document.getElementById('emailForm');
const feedbackForm = document.getElementById('feedbackForm');
const sendForm = document.getElementById('sendForm');
const inputSection = document.getElementById('inputSection');
const previewSection = document.getElementById('previewSection');
const feedbackSection = document.getElementById('feedbackSection');
const sendSection = document.getElementById('sendSection');
const status = document.getElementById('status');
const statusText = document.getElementById('statusText');
const toast = document.getElementById('toast');
const attachmentsInput = document.getElementById('attachments');
const attachmentList = document.getElementById('attachmentList');

// Buttons
const generateBtn = document.getElementById('generateBtn');
const sendBtn = document.getElementById('sendBtn');
const regenerateBtn = document.getElementById('regenerateBtn');
const startOverBtn = document.getElementById('startOverBtn');
const cancelFeedbackBtn = document.getElementById('cancelFeedbackBtn');
const cancelSendBtn = document.getElementById('cancelSendBtn');

// Display Elements
const emailPreview = document.getElementById('emailPreview');
const attemptBadge = document.getElementById('attemptBadge');
const feedbackHistory = document.getElementById('feedbackHistory');
const feedbackList = document.getElementById('feedbackList');

// File handling
let uploadedFiles = [];

// Utility Functions
function showLoading(message = 'Processing...') {
    statusText.textContent = message;
    status.style.display = 'block';
}

function hideLoading() {
    status.style.display = 'none';
}

function showToast(message, isError = false) {
    toast.textContent = message;
    toast.className = 'toast show' + (isError ? ' error' : '');
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function updateFeedbackHistory(feedbackArray) {
    if (feedbackArray.length > 0) {
        feedbackHistory.style.display = 'block';
        feedbackList.innerHTML = feedbackArray
            .map((fb, idx) => `<li><strong>${idx + 1}.</strong> ${fb}</li>`)
            .join('');
    } else {
        feedbackHistory.style.display = 'none';
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Handle file selection
attachmentsInput.addEventListener('change', async (e) => {
    const files = Array.from(e.target.files);
    
    if (files.length === 0) {
        attachmentList.innerHTML = '';
        uploadedFiles = [];
        return;
    }
    
    showLoading('📎 Uploading files...');
    
    try {
        const formData = new FormData();
        files.forEach(file => formData.append('files', file));
        
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            uploadedFiles = data.files;
            attachmentList.innerHTML = '<div class="attachment-items">' + 
                data.files.map(file => 
                    `<div class="attachment-item">
                        <span>📎 ${file.filename}</span>
                        <span class="file-size">${formatFileSize(file.size)}</span>
                    </div>`
                ).join('') + '</div>';
            showToast(`✅ ${files.length} file(s) uploaded successfully!`);
        } else {
            showToast('❌ ' + data.error, true);
            attachmentsInput.value = '';
        }
    } catch (error) {
        showToast('❌ Upload error: ' + error.message, true);
        attachmentsInput.value = '';
    } finally {
        hideLoading();
    }
});

// Generate Email
emailForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = {
        recipient: document.getElementById('recipient').value,
        subject: document.getElementById('subject').value,
        context: document.getElementById('context').value
    };
    
    showLoading('🤖 Generating email with AI...');
    
    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            emailPreview.textContent = data.email;
            attemptBadge.textContent = `Attempt #${data.generation_count}`;
            updateFeedbackHistory(data.feedback_history);
            
            // Hide input, show preview
            inputSection.style.display = 'none';
            previewSection.style.display = 'block';
            
            const attachInfo = uploadedFiles.length > 0 ? ` (${uploadedFiles.length} file(s) attached)` : '';
            showToast('✅ Email generated successfully!' + attachInfo);
        } else {
            showToast('❌ ' + data.error, true);
        }
    } catch (error) {
        showToast('❌ Error: ' + error.message, true);
    } finally {
        hideLoading();
    }
});

// Show Send Section
sendBtn.addEventListener('click', () => {
    previewSection.style.display = 'none';
    sendSection.style.display = 'block';
});

// Cancel Send
cancelSendBtn.addEventListener('click', () => {
    sendSection.style.display = 'none';
    previewSection.style.display = 'block';
});

// Send Email
sendForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const recipientEmail = document.getElementById('recipientEmail').value;
    
    showLoading('📧 Sending email...');
    
    try {
        const response = await fetch('/send', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ recipient_email: recipientEmail })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('✅ ' + data.message);
            
            // Reset form after 2 seconds
            setTimeout(() => {
                location.reload();
            }, 2000);
        } else {
            showToast('❌ ' + data.error, true);
            sendSection.style.display = 'none';
            previewSection.style.display = 'block';
        }
    } catch (error) {
        showToast('❌ Error: ' + error.message, true);
        sendSection.style.display = 'none';
        previewSection.style.display = 'block';
    } finally {
        hideLoading();
    }
});

// Show Feedback Section
regenerateBtn.addEventListener('click', () => {
    previewSection.style.display = 'none';
    feedbackSection.style.display = 'block';
});

// Cancel Feedback
cancelFeedbackBtn.addEventListener('click', () => {
    feedbackSection.style.display = 'none';
    previewSection.style.display = 'block';
    document.getElementById('feedback').value = '';
});

// Submit Feedback and Regenerate
feedbackForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const feedback = document.getElementById('feedback').value;
    
    showLoading('🔄 Regenerating with your feedback...');
    
    try {
        const response = await fetch('/regenerate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ feedback })
        });
        
        const data = await response.json();
        
        if (data.success) {
            emailPreview.textContent = data.email;
            attemptBadge.textContent = `Attempt #${data.generation_count}`;
            updateFeedbackHistory(data.feedback_history);
            
            // Clear feedback form and hide section
            document.getElementById('feedback').value = '';
            feedbackSection.style.display = 'none';
            previewSection.style.display = 'block';
            
            showToast('✅ Email regenerated with your feedback!');
        } else {
            showToast('❌ ' + data.error, true);
        }
    } catch (error) {
        showToast('❌ Error: ' + error.message, true);
    } finally {
        hideLoading();
    }
});

// Start Over
startOverBtn.addEventListener('click', async () => {
    if (confirm('Are you sure you want to start over? All progress will be lost.')) {
        showLoading('🔄 Clearing memory...');
        
        try {
            const response = await fetch('/clear', {
                method: 'POST'
            });
            
            const data = await response.json();
            
            if (data.success) {
                showToast('✅ Memory cleared. Starting fresh!');
                setTimeout(() => {
                    location.reload();
                }, 1000);
            } else {
                showToast('❌ ' + data.error, true);
            }
        } catch (error) {
            showToast('❌ Error: ' + error.message, true);
        } finally {
            hideLoading();
        }
    }
});

// Auto-hide toast on click
toast.addEventListener('click', () => {
    toast.classList.remove('show');
});
