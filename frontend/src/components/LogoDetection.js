import React, { useState, useRef } from 'react';
import { FaUpload, FaImage, FaCheckCircle, FaTimesCircle } from 'react-icons/fa';
import axios from 'axios';
import API_BASE_URL from '../config/api';
import './ImageUpload.css';

const LogoDetection = ({ onResult, setLoading }) => {
  const [selectedImage, setSelectedImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.type.startsWith('image/')) {
        setSelectedImage(file);
        const reader = new FileReader();
        reader.onloadend = () => {
          setPreview(reader.result);
        };
        reader.readAsDataURL(file);
      } else {
        alert('Please select a valid image file');
      }
    }
  };

  const handleUpload = async () => {
    if (!selectedImage) {
      alert('Please select an image first');
      return;
    }

    setLoading(true);
    
    try {
      // Create FormData to send image file
      const formData = new FormData();
      formData.append('image', selectedImage);
      
      // Call backend API for logo detection
      const response = await axios.post(`${API_BASE_URL}/detect-logo/`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      if (response.data.success) {
        const result = {
          type: 'logo_detection',
          success: true,
          data: {
            ...response.data.data,
            image: preview // Include preview for display
          }
        };
        console.log('LogoDetection result:', result); // Debug log
        onResult(result);
      } else {
        alert(response.data.error || 'Failed to detect logo');
      }
    } catch (err) {
      console.error('Error detecting logo:', err);
      if (err.response && err.response.data && err.response.data.error) {
        alert(err.response.data.error);
      } else if (err.message === 'Network Error') {
        alert('Cannot connect to server. Please ensure the backend is running on http://localhost:8000');
      } else {
        alert('An error occurred while detecting the logo. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
      setSelectedImage(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const clearImage = () => {
    setSelectedImage(null);
    setPreview(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="image-upload-container">
      <div className="section-header">
        <FaImage className="section-icon" />
        <h2>Detect Halal Logo</h2>
        <p>Upload product image to detect Halal certification logo</p>
      </div>

      <div 
        className="upload-area"
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        {preview ? (
          <div className="preview-container">
            <img src={preview} alt="Preview" className="preview-image" />
            <button className="clear-btn" onClick={(e) => { e.stopPropagation(); clearImage(); }}>
              <FaTimesCircle />
            </button>
          </div>
        ) : (
          <div className="upload-placeholder">
            <FaUpload className="upload-icon" />
            <p>Click or drag image here</p>
            <span className="upload-hint">Supports JPG, PNG, WEBP</span>
          </div>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={handleFileSelect}
          style={{ display: 'none' }}
        />
      </div>

      {selectedImage && (
        <div className="file-info">
          <p><strong>File:</strong> {selectedImage.name}</p>
          <p><strong>Size:</strong> {(selectedImage.size / 1024).toFixed(2)} KB</p>
        </div>
      )}

      <button 
        className="action-btn"
        onClick={handleUpload}
        disabled={!selectedImage}
      >
        <FaCheckCircle /> Detect Halal Logo
      </button>
    </div>
  );
};

export default LogoDetection;

