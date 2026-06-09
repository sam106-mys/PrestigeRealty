import { useQuery } from 'react-query';
import { Navigate, useLocation } from 'react-router-dom';
import { getCurrentUser } from '../api/api.js';
import { clearSession, getToken } from '../api/auth.js';

export default function RequireAdmin({ children }) {
  const location = useLocation();
  const hasToken = Boolean(getToken());
  const { data: user, isLoading, isError } = useQuery('current-user', getCurrentUser, {
    enabled: hasToken,
    retry: false,
    onError: clearSession
  });

  if (!hasToken) {
    return <Navigate to="/login" replace state={{ from: location.pathname, message: 'Please log in as an admin to continue.' }} />;
  }

  if (isLoading) return <main className="page">Checking access...</main>;

  if (isError || user?.role !== 'ADMIN') {
    clearSession();
    return <Navigate to="/login" replace state={{ from: location.pathname, message: 'Please log in as an admin to continue.' }} />;
  }

  return children;
}
