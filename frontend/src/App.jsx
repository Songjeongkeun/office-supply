import React, { useEffect, useState } from 'react';
import { getRole } from './api.js';
import RequestList from './screens/RequestList.jsx';
import RequestForm from './screens/RequestForm.jsx';
import RequestDetail from './screens/RequestDetail.jsx';

// 해시 라우팅: #/ (목록), #/new (등록), #/requests/{id} (상세). 브라우저 뒤로 가기로 이동할 수 있다.
function parseHash() {
  const hash = window.location.hash.replace(/^#/, '');
  if (hash === '/new') return { name: 'form' };
  const match = hash.match(/^\/requests\/(\d+)$/);
  if (match) return { name: 'detail', id: Number(match[1]) };
  return { name: 'list' };
}

export function navigate(path) {
  window.location.hash = path;
}

export default function App() {
  const [route, setRoute] = useState(parseHash());
  const role = getRole();

  useEffect(() => {
    const onChange = () => setRoute(parseHash());
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, []);

  return (
    <main className="page">
      {route.name === 'form' && <RequestForm role={role} navigate={navigate} />}
      {route.name === 'detail' && (
        <RequestDetail key={route.id} id={route.id} role={role} />
      )}
      {route.name === 'list' && <RequestList role={role} navigate={navigate} />}
    </main>
  );
}
