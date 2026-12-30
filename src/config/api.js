/**
 * Centralized API configuration utility for HTTPS & HTTP dynamic resolution.
 */
const getBaseUrl = () => {
    if (import.meta.env.VITE_API_URL) {
        return import.meta.env.VITE_API_URL.replace(/\/$/, '');
    }
    const protocol = typeof window !== 'undefined' && window.location.protocol === 'https:' ? 'https:' : 'http:';
    const hostname = typeof window !== 'undefined' ? (window.location.hostname || 'localhost') : 'localhost';
    return `${protocol}//${hostname}:8000`;
};

export const API_BASE_URL = getBaseUrl();

export const getApiUrl = (path) => {
    if (!path) return getBaseUrl();
    const cleanPath = path.startsWith('/') ? path : `/${path}`;
    return `${getBaseUrl()}${cleanPath}`;
};

