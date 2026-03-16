// ==================== SETTINGS PAGE ====================

document.addEventListener('DOMContentLoaded', () => {
    const uploadArea = document.getElementById('letterpad-upload');
    const fileInput = document.getElementById('letterpad-file');

    if (uploadArea && fileInput) {
        // Click to select file
        uploadArea.addEventListener('click', () => fileInput.click());

        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.style.backgroundColor = 'rgba(52, 152, 219, 0.1)';
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.style.backgroundColor = '';
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.style.backgroundColor = '';
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                uploadLetterpad();
            }
        });

        // File select change
        fileInput.addEventListener('change', uploadLetterpad);
    }
});

async function uploadLetterpad() {
    const fileInput = document.getElementById('letterpad-file');
    const file = fileInput.files[0];

    if (!file) return;

    if (file.type !== 'application/pdf') {
        showAlert('Please select a PDF file', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch('/api/letterpad', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Upload failed');
        }

        const data = await response.json();
        showAlert('Letterpad uploaded successfully', 'success');
        loadLetterpadInfo();
    } catch (error) {
        console.error('Error uploading letterpad:', error);
        showAlert('Error: ' + error.message, 'error');
    }
}

async function loadLetterpadInfo() {
    try {
        const data = await apiCall('/api/letterpad');
        const infoDiv = document.getElementById('letterpad-info');

        if (data.has_letterpad) {
            infoDiv.innerHTML = `
                <h4 class="letterpad-uploaded">✓ Letterpad Uploaded</h4>
                <p>Uploaded on: ${data.upload_date}</p>
                <p>This letterpad will be used as the background for all invoices and reports.</p>
                <button class="btn btn-secondary" onclick="document.getElementById('letterpad-file').click()">Replace</button>
            `;
        } else {
            infoDiv.innerHTML = '<p>No letterpad uploaded yet. Upload a PDF to use it as the background for invoices and reports.</p>';
        }
    } catch (error) {
        console.error('Error loading letterpad info:', error);
    }
}
