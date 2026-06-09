import { lazy, Suspense, useEffect, useState } from 'react';
import { QueryClient, QueryClientProvider, useQuery, useQueryClient } from 'react-query';
import { BrowserRouter, Link, Route, Routes } from 'react-router-dom';
import RequireAdmin from './components/RequireAdmin.jsx';
import { getCurrentUser } from './api/api.js';
import { clearSession, getToken } from './api/auth.js';

const queryClient = new QueryClient();
const Home = lazy(() => import('./pages/Home.jsx'));
const Listings = lazy(() => import('./pages/Listings.jsx'));
const PropertyPage = lazy(() => import('./pages/PropertyPage.jsx'));
const Login = lazy(() => import('./pages/Login.jsx'));
const Register = lazy(() => import('./pages/Register.jsx'));
const AdminProperties = lazy(() => import('./pages/AdminProperties.jsx'));

function AppNav() {
  const queryClient = useQueryClient();
  const [hasToken, setHasToken] = useState(Boolean(getToken()));
  const { data: user } = useQuery('current-user', getCurrentUser, {
    enabled: hasToken,
    retry: false,
    onError: () => {
      clearSession();
      setHasToken(false);
    }
  });

  useEffect(() => {
    function syncAuth() {
      setHasToken(Boolean(getToken()));
      queryClient.invalidateQueries('current-user');
    }
    window.addEventListener('auth-change', syncAuth);
    window.addEventListener('storage', syncAuth);
    return () => {
      window.removeEventListener('auth-change', syncAuth);
      window.removeEventListener('storage', syncAuth);
    };
  }, [queryClient]);

  function logout() {
    clearSession();
    queryClient.removeQueries('current-user');
    setHasToken(false);
  }

  return (
    <nav className="nav">
      <Link className="brand" to="/">PrestigeRealty</Link>
      <div className="nav-links">
        <Link to="/listings">Listings</Link>
        {user?.role === 'ADMIN' && <Link to="/admin">Admin</Link>}
        {hasToken ? (
          <button className="link-button" type="button" onClick={logout}>Logout</button>
        ) : (
          <Link to="/login">Login</Link>
        )}
      </div>
    </nav>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="app-shell">
          <AppNav />
          <Suspense fallback={<main className="page">Loading...</main>}>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/listings" element={<Listings />} />
              <Route path="/property/:id" element={<PropertyPage />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/admin" element={<RequireAdmin><AdminProperties /></RequireAdmin>} />
            </Routes>
          </Suspense>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
