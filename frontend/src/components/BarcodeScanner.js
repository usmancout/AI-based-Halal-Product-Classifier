import React, { useState, useRef, useEffect } from 'react';
import { FaQrcode, FaCamera, FaStop, FaCheckCircle } from 'react-icons/fa';
import { Html5Qrcode } from 'html5-qrcode';
import axios from 'axios';
import API_BASE_URL from '../config/api';
import './BarcodeScanner.css';

const BarcodeScanner = ({ onResult, setLoading }) => {
  const [isScanning, setIsScanning] = useState(false);
  const [scanResult, setScanResult] = useState(null);
  const [error, setError] = useState('');
  const scannerRef = useRef(null);
  const html5QrCodeRef = useRef(null);
  const isScanningRef = useRef(false);
  const isCleaningUpRef = useRef(false);

  // Cleanup function - properly stops before clearing
  const cleanupScanner = async () => {
    // Prevent multiple cleanup calls
    if (isCleaningUpRef.current) {
      return;
    }
    isCleaningUpRef.current = true;
    
    try {
      if (html5QrCodeRef.current) {
        const scanner = html5QrCodeRef.current;
        const wasScanning = isScanningRef.current;
        
        // Mark as not scanning immediately to prevent new scans
        isScanningRef.current = false;
        
        // First, manually stop all camera tracks before stopping scanner
        const container = document.getElementById("barcode-scanner");
        if (container) {
          const videos = container.querySelectorAll('video');
          videos.forEach(video => {
            try {
              if (video.srcObject) {
                const tracks = video.srcObject.getTracks();
                tracks.forEach(track => {
                  try {
                    track.stop();
                  } catch (e) {
                    // Track may already be stopped
                  }
                });
                video.srcObject = null;
              }
              // Pause video to prevent any ongoing operations
              video.pause();
              video.src = '';
              // Remove error handlers to prevent errors from propagating
              video.onabort = () => {}; // Empty function instead of null
              video.onerror = () => {}; // Empty function to catch errors
              video.onloadstart = null;
              video.onload = null;
              // Remove all event listeners by cloning and replacing
              try {
                // Create a new video element without event handlers
                const newVideo = document.createElement('video');
                newVideo.style.cssText = video.style.cssText;
                if (video.parentNode) {
                  video.parentNode.replaceChild(newVideo, video);
                }
              } catch (e) {
                // If replacing fails, just remove handlers
                video.onabort = () => {};
                video.onerror = () => {};
              }
            } catch (e) {
              // Ignore errors when cleaning up video
            }
          });
        }
        
        // Wait a moment for video operations to settle
        await new Promise(resolve => setTimeout(resolve, 150));
        
        if (wasScanning) {
          // Stop the scanning (wrap in try-catch to suppress errors)
          try {
            await scanner.stop();
          } catch (err) {
            // Ignore errors - scanner may already be stopped or aborting
            // This is expected during cleanup
          }
        }
        
        // Wait longer to ensure stop completes and video operations finish
        await new Promise(resolve => setTimeout(resolve, 200));
        
        // Then clear the scanner (errors here are expected)
        try {
          await scanner.clear();
        } catch (err) {
          // Ignore clear errors - may already be cleared or aborting
          // The onabort error occurs here - it's expected during cleanup
        }
        
        // Final cleanup of container
        if (container) {
          // Remove any remaining video elements
          const remainingVideos = container.querySelectorAll('video');
          remainingVideos.forEach(video => {
            if (video.srcObject) {
              video.srcObject.getTracks().forEach(track => track.stop());
              video.srcObject = null;
            }
            video.remove();
          });
          // Clear container after delay to ensure all operations complete
          setTimeout(() => {
            if (container && !isScanningRef.current) {
              container.innerHTML = '';
            }
          }, 150);
        }
      }
      
      html5QrCodeRef.current = null;
      isScanningRef.current = false;
      isCleaningUpRef.current = false;
    } catch (err) {
      console.error("Error during cleanup:", err);
      // Force cleanup even if errors occur
      html5QrCodeRef.current = null;
      isScanningRef.current = false;
      isCleaningUpRef.current = false;
      
      // Manual cleanup of container
      const container = document.getElementById("barcode-scanner");
      if (container) {
        const videos = container.querySelectorAll('video');
        videos.forEach(video => {
          try {
            // Remove all event handlers first
            video.onabort = null;
            video.onerror = null;
            video.onloadstart = null;
            video.onload = null;
            
            if (video.srcObject) {
              video.srcObject.getTracks().forEach(track => {
                try {
                  track.stop();
                } catch (e) {
                  // Ignore track stop errors
                }
              });
              video.srcObject = null;
            }
            video.pause();
            video.src = '';
          } catch (e) {
            // Ignore all errors during cleanup
          }
        });
        // Clear after tracks are stopped
        setTimeout(() => {
          if (container) {
            container.innerHTML = '';
          }
        }, 100);
      }
    }
  };

  // Add global error handler to suppress expected video errors
  useEffect(() => {
    const handleWindowError = (event) => {
      // Suppress expected errors from html5-qrcode library
      const errorMsg = event.error?.message || event.error?.toString() || event.message || '';
      if (errorMsg.includes('onabort') ||
          errorMsg.includes('onerror') ||
          errorMsg.includes('RenderedCameraImpl') ||
          errorMsg.includes('video surface') ||
          errorMsg.includes('video') && errorMsg.includes('error')) {
        // Prevent these errors from showing in console
        event.preventDefault();
        event.stopPropagation();
        return false;
      }
    };

    const handleUnhandledRejection = (event) => {
      // Suppress promise rejections from html5-qrcode
      const reason = event.reason?.message || event.reason?.toString() || '';
      if (reason.includes('onabort') ||
          reason.includes('onerror') ||
          reason.includes('RenderedCameraImpl') ||
          reason.includes('video surface')) {
        event.preventDefault();
      }
    };

    // Add error listeners
    window.addEventListener('error', handleWindowError, true);
    window.addEventListener('unhandledrejection', handleUnhandledRejection);
    
    // Cleanup on unmount
    return () => {
      window.removeEventListener('error', handleWindowError, true);
      window.removeEventListener('unhandledrejection', handleUnhandledRejection);
      
      // Force cleanup on unmount (synchronous)
      if (html5QrCodeRef.current) {
        const scanner = html5QrCodeRef.current;
        // Stop and clear (non-blocking, errors ignored)
        scanner.stop().catch(() => {}).finally(() => {
          scanner.clear().catch(() => {});
        });
        html5QrCodeRef.current = null;
      }
      isScanningRef.current = false;
      
      // Manual cleanup of video elements
      const container = document.getElementById("barcode-scanner");
      if (container) {
        const videos = container.querySelectorAll('video');
        videos.forEach(video => {
          if (video.srcObject) {
            video.srcObject.getTracks().forEach(track => track.stop());
            video.srcObject = null;
          }
        });
        container.innerHTML = '';
      }
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const startScanning = async () => {
    // Clean up any existing scanner first
    await cleanupScanner();
    
    // Small delay to ensure cleanup is complete
    await new Promise(resolve => setTimeout(resolve, 200));
    
    try {
      // Ensure the container is ready
      const container = document.getElementById("barcode-scanner");
      if (!container) {
        setError("Scanner container not found");
        return;
      }

      // Don't clear innerHTML here - let html5-qrcode manage it
      // Just update ref to prevent React from managing content
      isScanningRef.current = true;
      
      const html5QrCode = new Html5Qrcode("barcode-scanner");
      html5QrCodeRef.current = html5QrCode;
      
      await html5QrCode.start(
        { facingMode: "environment" },
        {
          fps: 10,
          qrbox: { width: 250, height: 250 },
          aspectRatio: 1.0
        },
        (decodedText, decodedResult) => {
          // Prevent multiple scans
          if (isScanningRef.current) {
            handleScanSuccess(decodedText);
          }
        },
        (errorMessage) => {
          // Suppress ALL expected errors during scanning and cleanup
          // These errors occur when scanner is stopped - they are normal and expected
          if (errorMessage && 
              (errorMessage.includes('onabort') || 
               errorMessage.includes('onerror') ||
               errorMessage.includes('abort') ||
               errorMessage.includes('error') ||
               errorMessage.includes('RenderedCameraImpl') ||
               errorMessage.includes('video surface') ||
               errorMessage.includes('NotFoundException'))) {
            // These are all expected - ignore silently
            return;
          }
          // Only log truly unexpected errors (none for now)
        }
      );
      
      // Set state AFTER scanner successfully starts
      setIsScanning(true);
      setError('');
    } catch (err) {
      console.error("Error starting scanner:", err);
      setError("Could not start camera. Please ensure you have granted camera permissions.");
      isScanningRef.current = false;
      setIsScanning(false);
      await cleanupScanner();
    }
  };

  const stopScanning = async () => {
    isScanningRef.current = false;
    setIsScanning(false);
    await cleanupScanner();
  };

  const handleScanSuccess = async (barcodeData) => {
    // Stop scanning immediately
    await stopScanning();
    
    setScanResult(barcodeData);
    setLoading(true);
    setError('');

    try {
      // Call backend API
      const response = await axios.post(`${API_BASE_URL}/verify-barcode/`, {
        barcode: barcodeData
      });

      if (response.data.success) {
        const result = {
          type: 'barcode_scan',
          ...response.data
        };
        onResult(result);
        setScanResult(null);
      } else {
        setError(response.data.error || 'Failed to verify barcode');
        setScanResult(null);
      }
    } catch (err) {
      console.error('Error verifying barcode:', err);
      if (err.response && err.response.data && err.response.data.error) {
        setError(err.response.data.error);
      } else if (err.message === 'Network Error') {
        setError('Cannot connect to server. Please ensure the backend is running on http://localhost:8000');
      } else {
        setError('An error occurred while verifying the barcode. Please try again.');
      }
      setScanResult(null);
    } finally {
      setLoading(false);
    }
  };

  const handleManualInput = () => {
    const manualBarcode = prompt('Enter barcode manually:');
    if (manualBarcode) {
      handleScanSuccess(manualBarcode);
    }
  };

  return (
    <div className="barcode-scanner-container">
      <div className="section-header">
        <FaQrcode className="section-icon" />
        <h2>Scan Barcode</h2>
        <p>Scan product barcode for verification</p>
      </div>

      <div className="scanner-wrapper">
        <div id="barcode-scanner" className="scanner-area" ref={scannerRef}>
          {/* Scanner container - managed by html5-qrcode when scanning */}
        </div>
        {/* Placeholder overlay - separate from scanner container to avoid React DOM conflicts */}
        {!isScanning && !html5QrCodeRef.current && (
          <div className="scanner-placeholder-overlay">
            <div className="scanner-placeholder">
              <FaQrcode className="scanner-icon" />
              <p>Click "Start Scanner" to begin</p>
              <span className="scanner-hint">Allow camera access when prompted</span>
            </div>
          </div>
        )}
      </div>

      <div className="scanner-controls">
        {!isScanning ? (
          <>
            <button className="action-btn primary" onClick={startScanning}>
              <FaCamera /> Start Scanner
            </button>
            <button className="action-btn secondary" onClick={handleManualInput}>
              <FaCheckCircle /> Enter Manually
            </button>
          </>
        ) : (
          <button className="action-btn stop" onClick={stopScanning}>
            <FaStop /> Stop Scanner
          </button>
        )}
      </div>

      {scanResult && (
        <div className="scan-result-preview">
          <p><strong>Scanned:</strong> {scanResult}</p>
        </div>
      )}
      
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}
    </div>
  );
};

export default BarcodeScanner;

