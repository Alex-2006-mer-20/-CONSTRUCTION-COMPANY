'use client';
import { useState, useEffect } from 'react';
import ApplicationForm from '../components/ApplicationForm';
import { useAuth } from '../context/AuthContext';

export default function CalculatorPage() {
  const [services, setServices] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [quantity, setQuantity] = useState('50');
  const [calculation, setCalculation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const { token } = useAuth();

  useEffect(() => {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    fetch(`${apiUrl}/api/services`)
      .then(res => res.json())
      .then(data => {
        setServices(data);
        if (data.length > 0) setSelectedId(String(data[0].id));
      });
  }, []);

  const currentService = services.find(s => String(s.id) === selectedId);
  const estimatedCost = calculation ? Number(calculation.total) : null;
  async function calculatePrice() {
      setLoading(true);
      setError("");
      setCalculation(null);

      try {
          const apiUrl =
              process.env.NEXT_PUBLIC_API_URL ||
              "http://localhost:8000";

          const res = await fetch(`${apiUrl}/api/calculator`, {
              method: "POST",
           headers: {
                "Content-Type": "application/json",
                ...(token ? {
                    Authorization: `Bearer ${token}`
                } : {})
                },
              body: JSON.stringify({
                  service_id: Number(selectedId),
                  quantity
              })
          });

          if (!res.ok) {
              throw new Error("Не удалось рассчитать стоимость");
          }

          const data = await res.json();

          setCalculation(data);

      } catch (err) {
          setError(err.message);
      } finally {
          setLoading(false);
      }
  }
  return (
    <div>
      <h1>Калькулятор ориентировочной стоимости работ</h1>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '32px' }}>
        <div style={{ background: '#f8fafc', padding: '24px', borderRadius: '8px', border: '1px solid #cbd5e1' }}>
          <div style={{ marginBottom: '16px' }}>
            <label><strong>1. Выберите направление работ:</strong></label><br />
            <select value={selectedId} disabled={loading} onChange={e => {
              setSelectedId(e.target.value);
              setCalculation(null);
              setError('');
            }} style={{ width: '100%', padding: '10px', marginTop: '6px' }}>
              {services.map(s => (
                <option key={s.id} value={s.id}>{s.title} ({s.price_per_unit} руб./{s.unit})</option>
              ))}
            </select>
          </div>

          <form onSubmit={e => { e.preventDefault(); calculatePrice(); }} style={{ marginBottom: '16px' }}>
            <label htmlFor="quantity"><strong>2. Количество {currentService && `(${currentService.unit})`}</strong></label><br />
            <input id="quantity" type="number" min="0.01" max="99999999.99" step="0.01" required value={quantity}
              disabled={loading} onChange={e => {
                setQuantity(e.target.value);
                setCalculation(null);
                setError('');
              }} />{' '}
            <button type="submit" disabled={!currentService || loading}>{loading ? 'Расчёт…' : 'Рассчитать'}</button>
          </form>
          {error && <p role="alert">{error}</p>}

          <div style={{ background: '#dbeafe', padding: '16px', borderRadius: '8px' }}>
            <div>Ориентировочная стоимость:</div>
                      {calculation && (
            <div style={{ marginBottom: '12px' }}>
                <p>
                    Стоимость без скидки:
                    {' '}
                    {Number(calculation.subtotal).toLocaleString('ru-RU')} руб.
                </p>

                <p>
                    Персональная скидка: {calculation.discount_percent}%
                </p>

                <p>
                    Экономия:
                    {' '}
                    {Number(calculation.discount_amount).toLocaleString('ru-RU')} руб.
                </p>
            </div>
        )}
            <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#1d4ed8' }}>
              {estimatedCost === null ? '—' : `${estimatedCost.toLocaleString('ru-RU')} руб.`}
            </div>
            <p style={{ fontSize: '12px', color: '#475569', marginBottom: 0 }}>
              * Расчёт носит предварительный характер на основании базовых тарифов. Окончательная смета определяется после осмотра объекта и уточнения условий работ.
            </p>
          </div>
        </div>

        <div>
          {calculation && (
            <ApplicationForm
              serviceId={calculation.service_id}
              quantity={calculation.quantity}
              estimatedCost={estimatedCost}
              initialDescription={`Расчёт из калькулятора: ${calculation.service_title}, ${calculation.quantity} ${calculation.unit}.`}
            />
          )}
        </div>
      </div>
    </div>
  );
}
