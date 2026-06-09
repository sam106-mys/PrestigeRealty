import { useState } from 'react';
import { useQuery } from 'react-query';
import { Link } from 'react-router-dom';
import { AlertCircle, Bath, BedDouble, Search, Ruler } from 'lucide-react';
import { getProperties, searchProperties } from '../api/api.js';

export default function Listings() {
  const [filters, setFilters] = useState({ city: '', minPrice: '', maxPrice: '' });
  const [submitted, setSubmitted] = useState(null);
  const hasFilters = submitted && Object.keys(submitted).length > 0;
  const { data = [], isLoading, isError, error } = useQuery(
    ['properties', submitted],
    () => (hasFilters ? searchProperties(submitted) : getProperties()),
    { retry: false }
  );

  function handleSearch(event) {
    event.preventDefault();
    setSubmitted(Object.fromEntries(Object.entries(filters).filter(([, value]) => value !== '')));
  }

  return (
    <main className="page">
      <div className="toolbar">
        <h1>Listings</h1>
      </div>
      <form className="filter-bar" onSubmit={handleSearch}>
        <input placeholder="City" value={filters.city} onChange={(event) => setFilters({ ...filters, city: event.target.value })} />
        <input placeholder="Min price" type="number" value={filters.minPrice} onChange={(event) => setFilters({ ...filters, minPrice: event.target.value })} />
        <input placeholder="Max price" type="number" value={filters.maxPrice} onChange={(event) => setFilters({ ...filters, maxPrice: event.target.value })} />
        <button className="btn" type="submit"><Search size={18} /> Search</button>
      </form>
      {isLoading ? <p>Loading...</p> : isError ? (
        <p className="error"><AlertCircle size={18} /> {error.response?.data?.error || 'Could not load listings. Check that the backend is running.'}</p>
      ) : (
        <section className="grid">
          {data.map((property) => (
            <Link className="card" to={`/property/${property.id}`} key={property.id}>
              <img className="image" src={property.imageUrl || 'https://images.unsplash.com/photo-1564013799919-ab600027ffc6?auto=format&fit=crop&w=900&q=80'} alt="" />
              <div className="card-body">
                <strong>{property.title}</strong>
                <span>{property.city}, {property.state}</span>
                <span>${Number(property.price || 0).toLocaleString()}</span>
                <span><BedDouble size={16} /> {property.bedrooms || 0} <Bath size={16} /> {property.bathrooms || 0} <Ruler size={16} /> {property.areaSqft || 0} sqft</span>
              </div>
            </Link>
          ))}
        </section>
      )}
    </main>
  );
}
