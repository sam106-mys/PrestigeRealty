import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <main className="hero">
      <section className="page">
        <h1>PrestigeRealty</h1>
        <p>Curated homes, investment properties, and luxury listings managed from one fast, secure platform.</p>
        <Link className="btn" to="/listings">Browse listings</Link>
      </section>
    </main>
  );
}
