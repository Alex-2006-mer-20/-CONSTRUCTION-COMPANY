'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';

export default function RegisterPage() {
    const router = useRouter();

    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    async function handleRegister(e) {
        e.preventDefault();
        setError('');

        if (password !== confirmPassword) {
            setError('Пароли не совпадают');
            return;
        }

        setLoading(true);

        try {
            const apiUrl = process.env.NEXT_PUBLIC_API_URL
                || 'http://localhost:8000';

            const response = await fetch(
                `${apiUrl}/api/auth/register`,
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        name: name.trim(),
                        email: email.trim(),
                        password
                    })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    typeof data.detail === 'string'
                        ? data.detail
                        : 'Проверьте правильность введённых данных'
                );
            }

            router.push('/login');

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
            <h1>Регистрация</h1>

            <form
                onSubmit={handleRegister}
                style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '16px'
                }}
            >
                <label>
                    Имя
                    <input
                        type="text"
                        value={name}
                        onChange={e => setName(e.target.value)}
                        minLength={2}
                        maxLength={100}
                        autoComplete="name"
                        required
                    />
                </label>

                <label>
                    Электронная почта
                    <input
                        type="email"
                        value={email}
                        onChange={e => setEmail(e.target.value)}
                        maxLength={100}
                        autoComplete="email"
                        required
                    />
                </label>

                <label>
                    Пароль
                    <input
                        type="password"
                        value={password}
                        onChange={e => setPassword(e.target.value)}
                        minLength={8}
                        maxLength={128}
                        autoComplete="new-password"
                        required
                    />
                </label>

                <label>
                    Повторите пароль
                    <input
                        type="password"
                        value={confirmPassword}
                        onChange={e => setConfirmPassword(e.target.value)}
                        autoComplete="new-password"
                        required
                    />
                </label>

                {error && (
                    <p role="alert" style={{ color: 'red' }}>
                        {error}
                    </p>
                )}

                <button type="submit" disabled={loading}>
                    {loading
                        ? 'Регистрация...'
                        : 'Зарегистрироваться'}
                </button>
            </form>

            <p>
                Уже есть аккаунт? <Link href="/login">Войти</Link>
            </p>
        </div>
    );
}