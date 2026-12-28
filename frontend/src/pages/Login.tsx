import { useState } from 'react';
import type { FormEvent } from 'react';
import api, { errorMessage } from '../services/api';

const Login = ({ onLogin }: { onLogin: () => void }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setError('');
    try {
      const { data } = await api.post('/auth/login', new URLSearchParams({ username, password }));
      localStorage.setItem('token', data.access_token);
      onLogin();
    } catch (e) {
      setError(errorMessage(e, "Can't reach the server."));
    }
  };

  return (
    <div style={{ minHeight: '100vh', width: '100vw', display: 'grid', placeItems: 'center' }}>
      <form onSubmit={submit} className="glass-card" style={{ width: '340px', padding: '2rem', display: 'grid', gap: '1rem' }}>
        <h1 style={{ margin: 0 }}>ADN Logistics</h1>
        <label>Username
          <input className="input-field" autoComplete="username" required value={username}
            onChange={e => setUsername(e.target.value)} />
        </label>
        <label>Password
          <input className="input-field" type="password" autoComplete="current-password" required value={password}
            onChange={e => setPassword(e.target.value)} />
        </label>
        {error && <p role="alert" style={{ color: 'var(--danger)', margin: 0 }}>{error}</p>}
        <button className="btn btn-primary" type="submit">Sign in</button>
      </form>
    </div>
  );
};

export default Login;
