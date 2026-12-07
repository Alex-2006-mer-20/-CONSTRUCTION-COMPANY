'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
    const router = useRouter();
    const { login, loading: authLoading } = useAuth();

    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    async function handleLogin(e) {
        e.preventDefault();

        setError('');
        setLoading(true);

        try {
            await login(email.trim(), password);

            router.replace('/calculator');

        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <div style={{
            maxWidth: '420px',
            margin: '40px auto'
        }}>
            <h1>Вход в аккаунт</h1>

            <form
                onSubmit={handleLogin}
                style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '16px'
                }}
            >
                <label>
                    Электронная почта
                    <input
                        type="email"
                        value={email}
                        onChange={e => setEmail(e.target.value)}
                        autoComplete="email"
                        maxLength={100}
                        required
                    />
                </label>

                <label>
                    Пароль
                    <input
                        type="password"
                        value={password}
                        onChange={e => setPassword(e.target.value)}
                        autoComplete="current-password"
                        required
                    />
                </label>

                {error && (
                    <p role="alert" style={{ color: 'red' }}>
                        {error}
                    </p>
                )}

                <button
                    type="submit"
                    disabled={loading || authLoading}
                >
                    {loading ? 'Вход...' : 'Войти'}
                </button>
            </form>

            <p>
                Нет аккаунта?{' '}
                <Link href="/register">
                    Зарегистрироваться
                </Link>
            </p>
        </div>
    );
}