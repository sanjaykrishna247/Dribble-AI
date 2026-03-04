/** Dribble AI - Authentication Context. */
import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(localStorage.getItem('token'));
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        const savedUser = localStorage.getItem('user');
        if (savedUser && token) {
            setUser(JSON.parse(savedUser));
        }
    }, [token]);

    const login = async (email, password) => {
        setLoading(true);
        try {
            const res = await api.post('/api/auth/login', { email, password });
            const { access_token, user_id, name } = res.data;
            localStorage.setItem('token', access_token);
            localStorage.setItem('user', JSON.stringify({ id: user_id, name, email }));
            setToken(access_token);
            setUser({ id: user_id, name, email });
            return { success: true };
        } catch (err) {
            return { success: false, error: err.response?.data?.detail || 'Login failed' };
        } finally {
            setLoading(false);
        }
    };

    const register = async (name, email, password) => {
        setLoading(true);
        try {
            const res = await api.post('/api/auth/register', { name, email, password });
            const { access_token, user_id } = res.data;
            localStorage.setItem('token', access_token);
            localStorage.setItem('user', JSON.stringify({ id: user_id, name, email }));
            setToken(access_token);
            setUser({ id: user_id, name, email });
            return { success: true };
        } catch (err) {
            return { success: false, error: err.response?.data?.detail || 'Registration failed' };
        } finally {
            setLoading(false);
        }
    };

    const logout = () => {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        setToken(null);
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, token, loading, login, register, logout, isAuthenticated: !!token }}>
            {children}
        </AuthContext.Provider>
    );
}

export const useAuth = () => useContext(AuthContext);
