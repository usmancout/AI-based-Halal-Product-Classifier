import React from 'react';
import { FaQuran } from 'react-icons/fa';
import './Header.css';

const Header = () => {
  return (
    <header className="header">
      <div className="header-content">
        <div className="logo-container">
          <FaQuran className="logo-icon" />
          <h1 className="logo-text">Halal Product Identifier</h1>
        </div>
        <p className="tagline">Verify products with confidence using AI-powered detection</p>
      </div>
    </header>
  );
};

export default Header;

