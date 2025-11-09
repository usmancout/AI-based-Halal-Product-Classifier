import React, { useState } from 'react';
import { FaBarcode, FaSearch, FaCheckCircle, FaTimesCircle } from 'react-icons/fa';
import axios from 'axios';
import API_BASE_URL from '../config/api';
import './ProductCode.css';

const ProductCode = ({ onResult, setLoading }) => {
  const [productCode, setProductCode] = useState('');
  const [error, setError] = useState('');

  const validateECode = (code) => {
    // E-Code validation: typically starts with E followed by numbers (e.g., E100, E621, E904)
    const eCodePattern = /^E\d{3,4}$/i;
    return eCodePattern.test(code.trim());
  };

  const handleVerify = async () => {
    const trimmedCode = productCode.trim();
    
    if (!trimmedCode) {
      setError('Please enter a product code');
      return;
    }

    // Validate E-Code format
    if (!validateECode(trimmedCode)) {
      setError('Invalid E-Code format. Please enter a valid E-Code (e.g., E100, E621)');
      return;
    }

    setError('');
    setLoading(true);

    try {
      // Call backend API
      const response = await axios.post(`${API_BASE_URL}/verify-ecode/`, {
        code: trimmedCode.toUpperCase()
      });

      if (response.data.success) {
        const result = {
          type: 'ecode_verification',
          ...response.data
        };
        onResult(result);
      } else {
        setError(response.data.error || 'Failed to verify E-Code');
      }
    } catch (err) {
      console.error('Error verifying E-Code:', err);
      if (err.response && err.response.data && err.response.data.error) {
        setError(err.response.data.error);
      } else if (err.message === 'Network Error') {
        setError('Cannot connect to server. Please ensure the backend is running on http://localhost:8000');
      } else {
        setError('An error occurred while verifying the E-Code. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleVerify();
    }
  };

  return (
    <div className="product-code-container">
      <div className="section-header">
        <FaBarcode className="section-icon" />
        <h2>Enter Product Code</h2>
        <p>Verify E-Code for Halal compliance</p>
      </div>

      <div className="input-group">
        <div className="input-wrapper">
          <FaBarcode className="input-icon" />
          <input
            type="text"
            className="code-input"
            placeholder="Enter E-Code (e.g., E100, E621)"
            value={productCode}
            onChange={(e) => {
              setProductCode(e.target.value);
              setError('');
            }}
            onKeyPress={handleKeyPress}
          />
        </div>
        {error && (
          <div className="error-message">
            <FaTimesCircle /> {error}
          </div>
        )}
      </div>

      <div className="code-examples">
        <p className="examples-title">Common E-Codes:</p>
        <div className="example-tags">
          <span className="example-tag halal">E100 (Halal)</span>
          <span className="example-tag halal">E101 (Halal)</span>
          <span className="example-tag check">E621 (Check)</span>
          <span className="example-tag check">E904 (Check)</span>
        </div>
      </div>

      <button className="action-btn" onClick={handleVerify}>
        <FaSearch /> Verify E-Code
      </button>
    </div>
  );
};

export default ProductCode;

