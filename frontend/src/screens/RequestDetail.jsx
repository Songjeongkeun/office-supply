import React, { useEffect, useState } from 'react';
import {
  approveRequest,
  cancelRequest,
  getRequest,
  MSG_VALIDATION,
  payRequest,
  rejectRequest,
  updateRequest,
} from '../api.js';

// SCR-003 신청 상세 화면
export default function RequestDetail({ id, role }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [editing, setEditing] = useState(false);
  const [itemName, setItemName] = useState('');
  const [quantity, setQuantity] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let alive = true;
    getRequest(id)
      .then((d) => alive && setData(d))
      .catch((e) => alive && setError(e.message));
    return () => {
      alive = false;
    };
  }, [id]);

  async function run(action) {
    if (busy) return;
    setBusy(true);
    setError(null);
    try {
      const updated = await action();
      setData(updated);
      setEditing(false);
    } catch (e) {
      setError(e.message);
      if (e.status === 409) {
        // 상세 화면에서 현재 상태를 확인할 수 있도록 최신 값을 다시 읽는다.
        try {
          setData(await getRequest(id));
          setEditing(false);
        } catch (_) {
          /* 무시 */
        }
      }
    } finally {
      setBusy(false);
    }
  }

  function startEdit() {
    setItemName(data.item_name);
    setQuantity(String(data.quantity));
    setError(null);
    setEditing(true);
  }

  function save() {
    const name = itemName.trim();
    const qty = Number(quantity);
    if (name.length < 1 || name.length > 100 || quantity === '' || !Number.isInteger(qty) || qty < 1 || qty > 100) {
      setError(MSG_VALIDATION);
      return;
    }
    run(() => updateRequest(id, name, qty));
  }

  const pending = data && data.status === '신청 대기';
  const approved = data && data.status === '승인 완료';

  return (
    <section>
      <h1>신청 상세</h1>
      {data && (
        <>
          <span className="badge">{data.status}</span>
          {editing ? (
            <div className="detail">
              <label>
                품목명
                <input type="text" value={itemName} onChange={(e) => setItemName(e.target.value)} />
              </label>
              <label>
                수량
                <input type="number" value={quantity} onChange={(e) => setQuantity(e.target.value)} />
              </label>
            </div>
          ) : (
            <dl className="detail">
              <dt>품목명</dt>
              <dd>{data.item_name}</dd>
              <dt>수량</dt>
              <dd>{data.quantity}</dd>
            </dl>
          )}
          <div className="actions">
            {editing && (
              <button type="button" disabled={busy || !pending} onClick={save}>
                저장
              </button>
            )}
            {!editing && role === 'employee' && pending && (
              <>
                <button type="button" disabled={busy} onClick={startEdit}>
                  수정
                </button>
                <button type="button" disabled={busy} onClick={() => run(() => cancelRequest(id))}>
                  취소
                </button>
              </>
            )}
            {role === 'admin' && pending && (
              <>
                <button type="button" disabled={busy} onClick={() => run(() => approveRequest(id))}>
                  승인
                </button>
                <button type="button" disabled={busy} onClick={() => run(() => rejectRequest(id))}>
                  반려
                </button>
              </>
            )}
            {role === 'admin' && approved && (
              <button type="button" disabled={busy} onClick={() => run(() => payRequest(id))}>
                지급 확인
              </button>
            )}
          </div>
        </>
      )}
      {error && (
        <p className="message error" role="alert">
          {error}
        </p>
      )}
    </section>
  );
}
