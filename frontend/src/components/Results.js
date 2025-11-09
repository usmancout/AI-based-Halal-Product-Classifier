import React, { useState, useRef, useEffect } from 'react';
import { FaCheckCircle, FaTimesCircle, FaInfoCircle, FaArrowLeft, FaSpinner } from 'react-icons/fa';
import './Results.css';

const Results = ({ data, onClose, loading }) => {
  if (loading) {
    return (
      <div className="results-overlay">
        <div className="results-container loading">
          <FaSpinner className="spinner" />
          <p>Processing your request...</p>
        </div>
      </div>
    );
  }

  if (!data || !data.success) {
    return (
      <div className="results-overlay">
        <div className="results-container error">
          <button className="close-btn" onClick={onClose}>
            <FaArrowLeft /> Back
          </button>
          <div className="result-header error">
            <FaTimesCircle className="result-icon error" />
            <h2>Error</h2>
          </div>
          <p>Unable to process your request. Please try again.</p>
        </div>
      </div>
    );
  }

  const { type, data: resultData } = data;
  // For logo detection, use detectionStatus instead of halalStatus
  const isHalal = resultData.halalStatus === 'HALAL' || resultData.detectionStatus === 'Detected';
  const isHaram = resultData.halalStatus === 'HARAM' || resultData.detectionStatus === 'Not Detected';
  const statusClass = isHalal ? 'halal' : isHaram ? 'haram' : resultData.halalStatus === 'CHECK_REQUIRED' ? 'check' : 'unknown';

  // Logo Detection Results Component (separate component to use hooks)
  const LogoDetectionResults = ({ resultData }) => {
    const [imageLoaded, setImageLoaded] = useState(false);
    const imageRef = useRef(null);
    const canvasRef = useRef(null);

    useEffect(() => {
      if (resultData.image && resultData.boxes && resultData.boxes.length > 0 && imageRef.current && imageLoaded) {
        const img = imageRef.current;
        const canvas = canvasRef.current;
        
        if (canvas && img.complete && img.naturalWidth > 0) {
          // Wait for next frame to ensure layout is complete
          const drawBoxes = () => {
            const ctx = canvas.getContext('2d');
            const rect = img.getBoundingClientRect();
            
            // Set canvas size to match displayed image size
            canvas.width = rect.width;
            canvas.height = rect.height;
            
            // Clear canvas
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            // Calculate scale factors from natural image to displayed image
            const scaleX = canvas.width / img.naturalWidth;
            const scaleY = canvas.height / img.naturalHeight;
            
            // Draw bounding boxes
            resultData.boxes.forEach((box, index) => {
              const [x1, y1, x2, y2] = box.bbox;
              const scaledX1 = x1 * scaleX;
              const scaledY1 = y1 * scaleY;
              const scaledX2 = x2 * scaleX;
              const scaledY2 = y2 * scaleY;
              const width = scaledX2 - scaledX1;
              const height = scaledY2 - scaledY1;
              
              // Draw rectangle with green color (YOLO style)
              ctx.strokeStyle = '#00ff00'; // Bright green like YOLO
              ctx.lineWidth = 2;
              ctx.strokeRect(scaledX1, scaledY1, width, height);
              
              // Prepare label text (class name + confidence)
              const className = box.class_name || resultData.logoType || 'Halal Logo';
              const confidence = (box.confidence * 100).toFixed(0);
              const label = `${className} ${confidence}`;
              
              // Draw label background (green box above the detection box)
              ctx.fillStyle = '#00ff00'; // Green background
              ctx.font = 'bold 13px Arial, sans-serif';
              const textMetrics = ctx.measureText(label);
              const textWidth = textMetrics.width;
              const textHeight = 18;
              const padding = 4;
              
              // Position label above the bounding box
              let labelY = scaledY1 - textHeight;
              
              // If label would go above image, place it inside the box at the top
              if (labelY < 0) {
                labelY = scaledY1;
              }
              
              // Draw label background rectangle
              ctx.fillRect(
                scaledX1, 
                labelY, 
                textWidth + (padding * 2), 
                textHeight
              );
              
              // Draw label text (white text on green background)
              ctx.fillStyle = '#000000'; // Black text for better contrast
              ctx.fillText(label, scaledX1 + padding, labelY + textHeight - 4);
            });
          };
          
          // Use requestAnimationFrame to ensure layout is complete
          requestAnimationFrame(drawBoxes);
        }
      }
    }, [resultData.image, resultData.boxes, imageLoaded]);

    const handleImageLoad = () => {
      if (imageRef.current) {
        setImageLoaded(true);
      }
    };

    return (
      <div className="result-content">
        {/* Always show image when detected, or when image is available */}
        {(resultData.detected || resultData.image) && (
          <div className="result-image" style={{ 
            position: 'relative', 
            display: 'inline-block', 
            width: '100%',
            backgroundColor: '#1a1a1a',
            padding: '10px',
            borderRadius: '8px',
            marginBottom: '1.5rem',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.3)'
          }}>
            {resultData.image ? (
              <>
                <img 
                  ref={imageRef}
                  src={resultData.image} 
                  alt="Product with Halal logo detection" 
                  onLoad={handleImageLoad}
                  onError={(e) => {
                    console.error('Image load error:', e);
                    console.log('Image src:', resultData.image);
                  }}
                  style={{ 
                    maxWidth: '100%', 
                    height: 'auto', 
                    display: 'block', 
                    width: '100%',
                    borderRadius: '4px'
                  }}
                />
                {resultData.boxes && resultData.boxes.length > 0 && imageLoaded && (
                  <canvas
                    ref={canvasRef}
                    style={{
                      position: 'absolute',
                      top: '10px',
                      left: '10px',
                      pointerEvents: 'none',
                      width: 'calc(100% - 20px)',
                      height: 'calc(100% - 20px)'
                    }}
                  />
                )}
              </>
            ) : (
              <div style={{ 
                padding: '2rem', 
                textAlign: 'center', 
                color: '#888',
                fontStyle: 'italic',
                minHeight: '200px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: '#2a2a2a',
                borderRadius: '4px'
              }}>
                Image preview not available
              </div>
            )}
          </div>
        )}
        <div className="status-badge large" data-status={resultData.detected ? 'halal' : 'haram'}>
          {resultData.detected ? <FaCheckCircle /> : <FaTimesCircle />}
          <span>{resultData.detectionStatus || (resultData.detected ? 'Detected' : 'Not Detected')}</span>
        </div>
        {resultData.detected !== undefined && (
          <div className="result-item">
            <strong>Logo Detected:</strong> {resultData.detected ? 'Yes' : 'No'}
          </div>
        )}
        {resultData.logoType && (
          <div className="result-item">
            <strong>Detected Logo Type:</strong> {resultData.logoType}
          </div>
        )}
        {resultData.logoCount !== undefined && (
          <div className="result-item">
            <strong>Number of Logos:</strong> {resultData.logoCount}
          </div>
        )}
        {resultData.confidence && (
          <div className="result-item">
            <strong>Confidence:</strong> {(resultData.confidence * 100).toFixed(1)}%
          </div>
        )}
        {resultData.description && (
          <div className="result-description">
            {resultData.description}
          </div>
        )}
        {resultData.recommendations && resultData.recommendations.length > 0 && (
          <div className="recommendations">
            <h3>Recommendations:</h3>
            <ul>
              {resultData.recommendations.map((rec, idx) => (
                <li key={idx}>{rec}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    );
  };

  const renderLogoDetectionResults = () => {
    return <LogoDetectionResults resultData={resultData} />;
  };

  const renderIngredientAnalysisResults = () => (
    <div className="result-content">
      {resultData.image && (
        <div className="result-image">
          <img src={resultData.image} alt="Product ingredients" />
        </div>
      )}
      <div className="status-badge large" data-status={statusClass}>
        {isHalal ? <FaCheckCircle /> : isHaram ? <FaTimesCircle /> : <FaInfoCircle />}
        <span>{resultData.halalStatus}</span>
      </div>
      {resultData.confidence && (
        <div className="result-item">
          <strong>Confidence:</strong> {(resultData.confidence * 100).toFixed(1)}%
        </div>
      )}
      {resultData.probabilities && (
        <div className="result-item">
          <strong>Probabilities:</strong>
          <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem' }}>
            <li>Halal: {(resultData.probabilities.halal * 100).toFixed(1)}%</li>
            <li>Haram: {(resultData.probabilities.haram * 100).toFixed(1)}%</li>
          </ul>
        </div>
      )}
      {resultData.extractedText && (
        <div className="result-item">
          <strong>Extracted Ingredients:</strong>
          <div style={{ 
            marginTop: '0.5rem', 
            padding: '0.75rem', 
            background: '#f8f9fa', 
            borderRadius: '5px',
            maxHeight: '150px',
            overflowY: 'auto',
            fontSize: '0.9rem',
            lineHeight: '1.5'
          }}>
            {resultData.extractedText}
          </div>
        </div>
      )}
      {resultData.description && (
        <div className="result-description">
          {resultData.description}
        </div>
      )}
      {resultData.recommendations && resultData.recommendations.length > 0 && (
        <div className="recommendations">
          <h3>Recommendations:</h3>
          <ul>
            {resultData.recommendations.map((rec, idx) => (
              <li key={idx}>{rec}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );

  const renderECodeResults = () => (
    <div className="result-content">
      <div className="status-badge large" data-status={statusClass}>
        {isHalal ? <FaCheckCircle /> : isHaram ? <FaTimesCircle /> : <FaInfoCircle />}
        <span>{resultData.halalStatus}</span>
      </div>
      <div className="result-item">
        <strong>E-Code:</strong> {resultData.code}
      </div>
      {resultData.name && (
        <div className="result-item">
          <strong>Name:</strong> {resultData.name}
        </div>
      )}
      {resultData.category && (
        <div className="result-item">
          <strong>Category:</strong> {resultData.category}
        </div>
      )}
      {resultData.description && (
        <div className="result-description">
          {resultData.description}
        </div>
      )}
      {resultData.recommendations && resultData.recommendations.length > 0 && (
        <div className="recommendations">
          <h3>Recommendations:</h3>
          <ul>
            {resultData.recommendations.map((rec, idx) => (
              <li key={idx}>{rec}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );

  const renderBarcodeResults = () => (
    <div className="result-content">
      <div className="status-badge large" data-status={statusClass}>
        <FaCheckCircle />
        <span>{resultData.halalStatus}</span>
      </div>
      <div className="result-item">
        <strong>Barcode:</strong> {resultData.barcode}
      </div>
      {resultData.productName && (
        <div className="result-item">
          <strong>Product:</strong> {resultData.productName}
        </div>
      )}
      {resultData.brand && (
        <div className="result-item">
          <strong>Brand:</strong> {resultData.brand}
        </div>
      )}
      {resultData.certification && (
        <div className="result-item">
          <strong>Certification:</strong> {resultData.certification}
        </div>
      )}
      {resultData.logoType && (
        <div className="result-item">
          <strong>Logo Type:</strong> {resultData.logoType}
        </div>
      )}
      {resultData.eCode && (
        <div className="result-item">
          <strong>E-Codes:</strong> {resultData.eCode}
        </div>
      )}
      {resultData.description && (
        <div className="result-description">
          {resultData.description}
        </div>
      )}
    </div>
  );

  const renderResults = () => {
    switch (type) {
      case 'logo_detection':
        return renderLogoDetectionResults();
      case 'ingredient_analysis':
        return renderIngredientAnalysisResults();
      case 'ecode_verification':
        return renderECodeResults();
      case 'barcode_scan':
        return renderBarcodeResults();
      default:
        return <p>Unknown result type</p>;
    }
  };

  return (
    <div className="results-overlay">
      <div className="results-container">
        <button className="close-btn" onClick={onClose}>
          <FaArrowLeft /> Back
        </button>
        <div className="result-header">
          <h2>Verification Results</h2>
        </div>
        {renderResults()}
      </div>
    </div>
  );
};

export default Results;

