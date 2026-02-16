// script.js

// Function to handle file upload
function handleFileUpload(event) {
    const fileInput = event.target;
    const files = fileInput.files;
    if (files.length === 0) {
        alert('No file selected!');
        return;
    }
    const file = files[0];
    uploadFile(file);
}

// Function to upload the file
function uploadFile(file) {
    const url = 'https://api.example.com/upload'; // replace with actual API endpoint
    const formData = new FormData();
    formData.append('file', file);

    const xhr = new XMLHttpRequest();
    xhr.open('POST', url, true);

    // Track progress
    xhr.upload.onprogress = function(event) {
        if (event.lengthComputable) {
            const percentComplete = (event.loaded / event.total) * 100;
            console.log(`Upload progress: ${percentComplete}%`);
        }
    };

    // Handle response
    xhr.onload = function() {
        if (xhr.status === 200) {
            console.log('File uploaded successfully:', xhr.responseText);
            // Process successful response
        } else {
            console.error('Upload failed:', xhr.statusText);
        }
    };

    xhr.onerror = function() {
        console.error('Upload error.');
    };

    xhr.send(formData);
}

// Function to set up DOM listeners
function setupListeners() {
    const fileInput = document.getElementById('fileInput');
    fileInput.addEventListener('change', handleFileUpload);
}

// Initialize the script
document.addEventListener('DOMContentLoaded', setupListeners);
