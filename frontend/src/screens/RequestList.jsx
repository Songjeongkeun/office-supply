import React, { useEffect, useState } from 'react';
import { listRequests, MSG_ACCESS } from '../api.js';

// SCR-001 신청 목록 화면
export default function RequestList({ role, navigate }) {
  const [items, setItems] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    let alive = true;
    listRequests()
      .then((data) => alive && setItems(data))
      .catch((e) => alive && setError(e.message || MSG_ACCESS));
    return () => {
      alive = false;
    };
  }, []);

  return (
    <section>
      <div className="header-row">
        <h1>신청 목록</h1>
        {role === 'employee' && (
          <button type="button" onClick={() => navigate('/new')}>
            신규 신청
          </button>
        )}
      </div>
      {error ? (
        <p className="message error" role="alert">
          {error}
        </p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>품목명</th>
              <th>수량</th>
              <th>신청 상태</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr
                key={item.id}
                className="clickable"
                onClick={() => navigate(`/requests/${item.id}`)}
              >
                <td>{item.item_name}</td>
                <td>{item.quantity}</td>
                <td>{item.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
