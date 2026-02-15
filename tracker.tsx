import React from 'react';
import ReactDOM from 'react-dom/client';
import AmbulanceTracker from './components/AmbulanceTracker';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
    <React.StrictMode>
        <AmbulanceTracker />
    </React.StrictMode>,
);
