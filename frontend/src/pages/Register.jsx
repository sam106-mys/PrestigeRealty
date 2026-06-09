import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useNavigate } from 'react-router-dom';
import { register } from '../api/api.js';
import { saveSession } from '../api/auth.js';

export default function Register() {
  const { register: field, handleSubmit } = useForm();
  const navigate = useNavigate();
  const [error, setError] = useState('');
  async function onSubmit(data) {
    setError('');
    try {
      const result = await register(data);
      saveSession(result);
      navigate('/listings');
    } catch (err) {
      setError(err.response?.data?.error || 'Registration failed. Check your details and try again.');
    }
  }
  return (
    <main className="page">
      <form className="form-grid" onSubmit={handleSubmit(onSubmit)}>
        <h1 className="span-2">Register</h1>
        {error && <p className="error span-2">{error}</p>}
        <label>Name<input {...field('name', { required: true })} /></label>
        <label>Email<input type="email" {...field('email', { required: true })} /></label>
        <label>Password<input type="password" {...field('password', { required: true, minLength: 8 })} /></label>
        <button className="btn" type="submit">Register</button>
      </form>
    </main>
  );
}
