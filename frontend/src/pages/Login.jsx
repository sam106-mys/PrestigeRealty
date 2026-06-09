import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import { login } from '../api/api.js';
import { saveSession } from '../api/auth.js';

export default function Login() {
  const { register: field, handleSubmit } = useForm();
  const navigate = useNavigate();
  const location = useLocation();
  const message = location.state?.message;
  const from = location.state?.from;
  const [error, setError] = useState('');
  async function onSubmit(data) {
    setError('');
    try {
      const result = await login(data);
      saveSession(result);
      navigate(from || (result.role === 'ADMIN' ? '/admin' : '/listings'), { replace: true });
    } catch (err) {
      setError(err.response?.data?.error || 'Login failed. Check your email and password.');
    }
  }
  return (
    <main className="page">
      <form className="form-grid" onSubmit={handleSubmit(onSubmit)}>
        <h1 className="span-2">Login</h1>
        {message && <p className="notice span-2">{message}</p>}
        {error && <p className="error span-2">{error}</p>}
        <label>Email<input type="email" {...field('email', { required: true })} /></label>
        <label>Password<input type="password" {...field('password', { required: true })} /></label>
        <button className="btn" type="submit">Login</button>
        <Link to="/register">Create account</Link>
      </form>
    </main>
  );
}
