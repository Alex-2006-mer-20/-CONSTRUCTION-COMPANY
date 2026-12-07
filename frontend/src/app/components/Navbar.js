'use client';


import Link from 'next/link';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
    const { user, loading, logout } = useAuth();
  return (
    <header style={{ background: '#1e293b', color: '#fff', padding: '16px 32px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <Link href="/" style={{ color: '#fff', fontWeight: 'bold', fontSize: '20px', textDecoration: 'none' }}>
        СтройПрофи Москва
      </Link>
      <nav style={{display: 'flex', gap: '20px', alignItems: 'center', flexWrap: 'wrap'}}>
        <Link href="/" style={{ color: '#e2e8f0', textDecoration: 'none' }}>Главная</Link>
        <Link href="/services" style={{ color: '#e2e8f0', textDecoration: 'none' }}>Услуги</Link>
        <Link href="/calculator" style={{ color: '#fbbf24', fontWeight: 'bold', textDecoration: 'none' }}>Калькулятор</Link>
        <Link href="/portfolio" style={{ color: '#e2e8f0', textDecoration: 'none' }}>Портфолио</Link>
        {user?.role === 'admin' && (<Link href="/admin" style={{color: '#94a3b8', textDecoration: 'none'}}>Админ-панель</Link>)}
          {!loading && (
            user ? (
                <>
                    <span style={{ color: '#fbbf24' }}>
                        {user.name}
                    </span>

                    <button
                        onClick={logout}
                        style={{
                            background: '#dc2626',
                            color: '#fff',
                            border: 'none',
                            borderRadius: '6px',
                            padding: '8px 16px',
                            cursor: 'pointer'
                        }}
                    >
                        Выйти
                    </button>
                </>
            ) : (
                <>
                    <Link href="/login" style={{
                        color: '#e2e8f0',
                        textDecoration: 'none'
                    }}>
                        Войти
                    </Link>

                    <Link href="/register" style={{
                        background: '#fbbf24',
                        color: '#1e293b',
                        padding: '8px 16px',
                        borderRadius: '6px',
                        textDecoration: 'none',
                        fontWeight: 'bold'
                    }}>
                        Регистрация
                    </Link>
                </>
            )
        )}
      </nav>
    </header>
  );
}
