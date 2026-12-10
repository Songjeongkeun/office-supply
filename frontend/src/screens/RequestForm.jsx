import React, { useState } from 'react';
import { createRequest, MSG_ACCESS, MSG_VALIDATION } from '../api.js';

// SCR-002 신청 등록 화면
export default function RequestForm({ role, navigate }) {
  const [itemName, setItemName] = useState('');
  const [quantity, setQuantity] = useState('');
  const [error, setError] = useState(role === 'employee' ? null : MSG_ACCESS);
  const [submitting, setSubmitting] = useState(false);

  async function submit(event) {
    event.preventDefault();
    if (submitting) return;
    const name = itemName.trim();
    const qty = Number(quantity);
    if (name.length < 1 || name.length > 100 || quantity === '' || !Number.isInteger(qty) || qty < 1 || qty > 100) {
      setError(MSG_VALIDATION);
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      const created = await createRequest(name, qty);
      navigate(`/requests/${created.id}`);
    } catch (e) {
      setError(e.message);
      setSubmitting(false);
    }
  }

  return (
    <section>
      <h1>신청 등록</h1>
      <form onSubmit={submit}>
        <label>
          품목명
          <input type="text" value={itemName} onChange={(e) => setItemName(e.target.value)} />
        </label>
        <label>
          수량
          <input
            type="number"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
          />
        </label>
        {role === 'employee' && (
          <button type="submit" disabled={submitting}>
            등록
          </button>
        )}
      </form>
      {error && (
        <p className="message error" role="alert">
          {error}
        </p>
      )}
    </section>
  );
}
