'use client';

import {
    createContext,
    useContext,
    useState,
    useEffect
} from 'react';

const AuthContext = createContext(null);

const apiUrl = process.env.NEXT_PUBLIC_API_URL
    || 'http://localhost:8000';

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(null);
    const [loading, setLoading] = useState(true);

    async function getCurrentUser(accessToken) {
        const response = await fetch(
            `${apiUrl}/api/auth/me`,
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`
                }
            }
        );

        if (!response.ok) {
            throw new Error('Не удалось получить данные пользователя');
        }

        return await response.json();
    }

    useEffect(() => {
        async function restoreSession() {
            const savedToken = sessionStorage.getItem('access_token');

            try {
                if (savedToken) {
                    const userData = await getCurrentUser(savedToken);

                    setToken(savedToken);
                    setUser(userData);
                }
            } catch {
                sessionStorage.removeItem('access_token');
            } finally {
                setLoading(false);
            }
        }

        restoreSession();
    }, []);

    async function login(email, password) {
        const response = await fetch(
            `${apiUrl}/api/auth/login`,
            {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password })
            }
        );

        if (!response.ok) {
            throw new Error('Не удалось войти. Проверьте данные');
        }

        const data = await response.json();
        const accessToken = data.access_token;

        const userData = await getCurrentUser(accessToken);

        sessionStorage.setItem('access_token', accessToken);

        setToken(accessToken);
        setUser(userData);
    }

    function logout() {
        sessionStorage.removeItem('access_token');
        setToken(null);
        setUser(null);
    }

    return (
        <AuthContext.Provider value={{
            user,
            token,
            loading,
            login,
            logout
        }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);

    if (!context) {
        throw new Error('useAuth must be used within AuthProvider');
    }

    return context;
}