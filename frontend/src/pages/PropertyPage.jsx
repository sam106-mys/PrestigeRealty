import { useMemo, useState } from 'react';
import { useMutation, useQuery } from 'react-query';
import { useNavigate, useParams } from 'react-router-dom';
import { Heart, Send } from 'lucide-react';
import { MapContainer, Marker, TileLayer } from 'react-leaflet';
import { getProperty, listSaved, saveProperty, submitInquiry, unsaveProperty } from '../api/api.js';
import { clearSession, getToken } from '../api/auth.js';

export default function PropertyPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [saved, setSaved] = useState(false);
  const [saveError, setSaveError] = useState('');
  const [inquiryMessage, setInquiryMessage] = useState('');
  const { data: property, isLoading, isError, error } = useQuery(['property', id], () => getProperty(id), { retry: false });
  useQuery(['saved-properties', id], listSaved, {
    enabled: Boolean(getToken()),
    retry: false,
    onSuccess: (items) => setSaved(items.some((item) => String(item.id) === String(id)))
  });
  const inquiry = useMutation(submitInquiry, {
    onSuccess: () => setInquiryMessage('Inquiry sent. The team will follow up with you.'),
    onError: (err) => setInquiryMessage(err.response?.data?.error || 'Could not send inquiry. Try again.')
  });
  const position = useMemo(() => (
    property?.latitude != null && property?.longitude != null
      ? [property.latitude, property.longitude]
      : null
  ), [property]);

  if (isLoading) return <main className="page">Loading...</main>;

  if (isError) {
    const message = error.response?.data?.error || 'Could not load this property. Check that the backend is running.';
    return (
      <main className="page">
        <section className="card-body">
          <h1>Property unavailable</h1>
          <p className="error">{message}</p>
        </section>
      </main>
    );
  }

  if (!property) {
    return (
      <main className="page">
        <section className="card-body">
          <h1>Property not found</h1>
        </section>
      </main>
    );
  }

  async function toggleSaved() {
    setSaveError('');
    if (!getToken()) {
      navigate('/login', { state: { from: `/property/${id}`, message: 'Please log in to save properties.' } });
      return;
    }
    const nextSaved = !saved;
    setSaved(nextSaved);
    try {
      nextSaved ? await saveProperty(id) : await unsaveProperty(id);
    } catch (err) {
      if (err.response?.status === 401) {
        clearSession();
        navigate('/login', { state: { from: `/property/${id}`, message: 'Please log in to save properties.' } });
        return;
      }
      setSaved(!nextSaved);
      setSaveError(err.response?.data?.error || 'Could not update saved property.');
    }
  }

  async function handleInquiry(event) {
    event.preventDefault();
    setInquiryMessage('');
    if (!getToken()) {
      navigate('/login', { state: { from: `/property/${id}`, message: 'Please log in to send an inquiry.' } });
      return;
    }
    const form = new FormData(event.currentTarget);
    try {
      await inquiry.mutateAsync({ propertyId: Number(id), name: form.get('name'), email: form.get('email'), phone: form.get('phone'), message: form.get('message') });
      event.currentTarget.reset();
    } catch (err) {
      if (err.response?.status === 401) {
        clearSession();
        navigate('/login', { state: { from: `/property/${id}`, message: 'Please log in to send an inquiry.' } });
      }
    }
  }

  return (
    <main className="page">
      <div className="toolbar">
        <div>
          <h1>{property.title}</h1>
          <p>{property.addressLine1}, {property.city}, {property.state}</p>
        </div>
        <button className="btn icon" onClick={toggleSaved} aria-label="Save property"><Heart fill={saved ? 'currentColor' : 'none'} /></button>
      </div>
      {saveError && <p className="error">{saveError}</p>}
      <img className="image" src={property.images?.[0] || 'https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1400&q=80'} alt="" />
      <section className="card-body">
        <h2>${Number(property.price || 0).toLocaleString()}</h2>
        <p>{property.description}</p>
      </section>
      {position && (
        <MapContainer className="map" center={position} zoom={13} scrollWheelZoom={false}>
          <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
          <Marker position={position} />
        </MapContainer>
      )}
      <form className="form-grid card-body" onSubmit={handleInquiry}>
        <h2 className="span-2">Inquiry</h2>
        <label>Name<input name="name" required /></label>
        <label>Email<input name="email" type="email" required /></label>
        <label>Phone<input name="phone" /></label>
        <label className="span-2">Message<textarea name="message" required rows="4" /></label>
        {inquiryMessage && <p className={inquiry.isError ? 'error span-2' : 'notice span-2'}>{inquiryMessage}</p>}
        <button className="btn" type="submit" disabled={inquiry.isLoading}><Send size={18} /> {inquiry.isLoading ? 'Sending...' : 'Send inquiry'}</button>
      </form>
    </main>
  );
}
