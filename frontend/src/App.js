import React, { useState } from 'react';
import './App.css';
import Header from './components/Header';
import ImageUpload from './components/ImageUpload';
import LogoDetection from './components/LogoDetection';
import ProductCode from './components/ProductCode';
import BarcodeScanner from './components/BarcodeScanner';
import Results from './components/Results';
import Chatbot from './components/Chatbot';

function App() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleResult = (data) => {
    setResults(data);
  };

  const clearResults = () => {
    setResults(null);
  };

  return (
    <div className="App">
      <Header />
        <main className="main-container">
          <div className="features-grid">
            <div className="feature-card">
              <LogoDetection onResult={handleResult} setLoading={setLoading} />
            </div>
            <div className="feature-card">
              <ImageUpload onResult={handleResult} setLoading={setLoading} />
            </div>
            <div className="feature-card">
              <ProductCode onResult={handleResult} setLoading={setLoading} />
            </div>
            <div className="feature-card">
              <BarcodeScanner onResult={handleResult} setLoading={setLoading} />
            </div>
          </div>
        {results && (
          <Results 
            data={results} 
            onClose={clearResults}
            loading={loading}
          />
        )}
      </main>
      <Chatbot />
    </div>
  );
}

export default App;

