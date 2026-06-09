import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useMutation, useQuery, useQueryClient } from 'react-query';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { AlertCircle, CheckCircle2, ChevronLeft, ChevronRight, ImagePlus, Mail, Plus, Reply, Trash2, X } from 'lucide-react';
import { createProperty, dashboard, deleteProperty, getPropertiesPage, listInquiries, updateInquiryStatus, uploadImage } from '../api/api.js';

const fields = [
  ['title', 'Title', 'text', true],
  ['price', 'Price', 'number', true],
  ['areaSqft', 'Area sqft', 'number', false],
  ['bedrooms', 'Bedrooms', 'number', false],
  ['bathrooms', 'Bathrooms', 'number', false],
  ['parkingSpaces', 'Parking', 'number', false],
  ['yearBuilt', 'Year built', 'number', false],
  ['addressLine1', 'Address', 'text', true],
  ['city', 'City', 'text', true],
  ['state', 'State', 'text', true],
  ['zipCode', 'Zip', 'text', false]
];

const validationRules = {
  price: { min: { value: 1, message: 'Price must be greater than 0' } },
  areaSqft: { min: { value: 0, message: 'Area cannot be negative' } },
  bedrooms: { min: { value: 0, message: 'Bedrooms cannot be negative' } },
  bathrooms: { min: { value: 0, message: 'Bathrooms cannot be negative' } },
  parkingSpaces: { min: { value: 0, message: 'Parking cannot be negative' } },
  yearBuilt: {
    min: { value: 1800, message: 'Year built must be 1800 or later' },
    max: { value: 2200, message: 'Year built must be 2200 or earlier' }
  }
};

function validationMessage(error) {
  const detail = error.response?.data?.details?.[0];
  if (!detail) return error.response?.data?.error || 'Could not create property. Check the required fields and try again.';
  const field = detail.loc?.filter((item) => item !== 'body').join('.') || 'field';
  return `${field}: ${detail.msg}`;
}

export default function AdminProperties() {
  const [open, setOpen] = useState(false);
  const [created, setCreated] = useState(null);
  const [previews, setPreviews] = useState([]);
  const [formError, setFormError] = useState('');
  const [uploadError, setUploadError] = useState('');
  const [uploading, setUploading] = useState(false);
  const [deleteError, setDeleteError] = useState('');
  const [page, setPage] = useState(0);
  const [inquiryPage, setInquiryPage] = useState(0);
  const [inquiryError, setInquiryError] = useState('');
  const qc = useQueryClient();
  const { data: propertyPage } = useQuery(['admin-properties', page], () => getPropertiesPage(page), { keepPreviousData: true });
  const { data: stats } = useQuery('dashboard', dashboard, { retry: false });
  const { data: inquiriesPage, isLoading: inquiriesLoading } = useQuery(['admin-inquiries', inquiryPage], () => listInquiries(inquiryPage), { keepPreviousData: true });
  const properties = propertyPage?.content || [];
  const inquiries = inquiriesPage?.content || [];
  const totalPages = propertyPage?.totalPages || 1;
  const isFirstPage = propertyPage?.first ?? page === 0;
  const isLastPage = propertyPage?.last ?? page >= totalPages - 1;
  const inquiryTotalPages = inquiriesPage?.totalPages || 1;
  const isFirstInquiryPage = inquiriesPage?.first ?? inquiryPage === 0;
  const isLastInquiryPage = inquiriesPage?.last ?? inquiryPage >= inquiryTotalPages - 1;
  const { register, handleSubmit, reset, formState: { errors } } = useForm({
    defaultValues: { propertyType: 'HOUSE', listingType: 'SALE', featured: 'false' }
  });
  const create = useMutation(createProperty, {
    onSuccess: (property) => {
      setCreated(property);
      qc.invalidateQueries('admin-properties');
      qc.invalidateQueries('dashboard');
      reset();
    }
  });
  const remove = useMutation(deleteProperty, {
    onSuccess: () => {
      setDeleteError('');
      qc.invalidateQueries('admin-properties');
      qc.invalidateQueries('dashboard');
    },
    onError: (err) => {
      setDeleteError(err.response?.data?.error || 'Could not delete property. Please try again.');
    }
  });
  const updateStatus = useMutation(({ id, status }) => updateInquiryStatus(id, status), {
    onSuccess: () => {
      setInquiryError('');
      qc.invalidateQueries('admin-inquiries');
      qc.invalidateQueries('dashboard');
    },
    onError: (err) => {
      setInquiryError(err.response?.data?.error || 'Could not update inquiry status. Please try again.');
    }
  });

  async function onDelete(property) {
    const confirmed = window.confirm(`Delete "${property.title}"? This listing will be permanently removed.`);
    if (!confirmed) return;
    await remove.mutateAsync(property.id);
  }

  async function onSubmit(data) {
    setFormError('');
    const numeric = ['price', 'areaSqft', 'bedrooms', 'bathrooms', 'parkingSpaces', 'yearBuilt'];
    numeric.forEach((key) => {
      if (data[key] === '' || data[key] == null) data[key] = null;
      else data[key] = Number(data[key]);
    });
    data.featured = data.featured === 'true';
    try {
      await create.mutateAsync(data);
    } catch (err) {
      setFormError(validationMessage(err));
    }
  }

  async function onImages(event) {
    const files = Array.from(event.target.files || []).filter((file) => file.size <= 10 * 1024 * 1024);
    setUploadError('');
    setPreviews((items) => {
      items.forEach((item) => URL.revokeObjectURL(item.url));
      return files.map((file) => ({ file, name: file.name, url: URL.createObjectURL(file) }));
    });
    event.target.value = '';
  }

  async function confirmUpload() {
    if (!created || previews.length === 0) return;
    setUploadError('');
    setUploading(true);
    try {
      let updated = created;
      for (const preview of previews) {
        const formData = new FormData();
        formData.append('file', preview.file);
        updated = await uploadImage(created.id, formData);
      }
      setCreated(updated);
      setPreviews((items) => {
        items.forEach((item) => URL.revokeObjectURL(item.url));
        return [];
      });
      qc.invalidateQueries('admin-properties');
      qc.invalidateQueries(['property', String(created.id)]);
    } catch (err) {
      setUploadError(err.response?.data?.error || 'Could not upload images. Please try again.');
    } finally {
      setUploading(false);
    }
  }

  return (
    <main className="page">
      <div className="toolbar">
        <h1>Admin</h1>
        <button className="btn" onClick={() => setOpen(true)}><Plus size={18} /> New property</button>
      </div>
      {stats && (
        <>
          <section className="stats-grid">
            <div className="stat-card"><span>Properties</span><strong>{stats.properties}</strong></div>
            <div className="stat-card"><span>Users</span><strong>{stats.users}</strong></div>
            <div className="stat-card"><span>New inquiries</span><strong>{stats.newInquiries}</strong></div>
            <div className="stat-card"><span>Featured</span><strong>{stats.featuredProperties}</strong></div>
          </section>
          <section className="card" style={{ height: 260, padding: 16, marginBottom: 18 }}>
            <ResponsiveContainer>
              <BarChart data={stats.monthlyStats || []}>
                <CartesianGrid stroke="#26364d" />
                <XAxis dataKey="month" stroke="#b8c7dc" />
                <YAxis stroke="#b8c7dc" />
                <Tooltip />
                <Bar dataKey="property_view" fill="#d4af37" />
              </BarChart>
            </ResponsiveContainer>
          </section>
        </>
      )}
      <section className="admin-section">
        <div className="toolbar">
          <h2>Inquiries</h2>
          <span>{inquiriesPage?.totalElements || 0} total</span>
        </div>
        {inquiryError && <p className="error" style={{ marginBottom: 18 }}><AlertCircle size={18} /> {inquiryError}</p>}
        {inquiriesLoading ? <p>Loading inquiries...</p> : inquiries.length === 0 ? (
          <p className="empty-state">No inquiries yet.</p>
        ) : (
          <div className="inquiry-list">
            {inquiries.map((inquiry) => (
              <article className="inquiry-item" key={inquiry.id}>
                <div className="inquiry-main">
                  <div className="toolbar inquiry-heading">
                    <div>
                      <strong>{inquiry.name}</strong>
                      <span>{inquiry.propertyTitle || `Property #${inquiry.propertyId}`}</span>
                    </div>
                    <span className={`status-pill status-${inquiry.status.toLowerCase()}`}>{inquiry.status}</span>
                  </div>
                  <p>{inquiry.message}</p>
                  <div className="inquiry-meta">
                    <span>{inquiry.email}</span>
                    {inquiry.phone && <span>{inquiry.phone}</span>}
                    <span>{new Date(inquiry.createdAt).toLocaleString()}</span>
                  </div>
                </div>
                <div className="inquiry-actions">
                  <button className="btn secondary" type="button" disabled={updateStatus.isLoading || inquiry.status === 'READ'} onClick={() => updateStatus.mutate({ id: inquiry.id, status: 'READ' })}>
                    <Mail size={18} /> Mark read
                  </button>
                  <button className="btn secondary" type="button" disabled={updateStatus.isLoading || inquiry.status === 'REPLIED'} onClick={() => updateStatus.mutate({ id: inquiry.id, status: 'REPLIED' })}>
                    <Reply size={18} /> Replied
                  </button>
                  <button className="btn secondary" type="button" disabled={updateStatus.isLoading || inquiry.status === 'CLOSED'} onClick={() => updateStatus.mutate({ id: inquiry.id, status: 'CLOSED' })}>
                    <CheckCircle2 size={18} /> Close
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
        <div className="toolbar" style={{ marginTop: 18 }}>
          <button className="btn secondary" type="button" disabled={isFirstInquiryPage} onClick={() => setInquiryPage((value) => Math.max(0, value - 1))}>
            <ChevronLeft size={18} /> Previous
          </button>
          <span>Page {inquiryPage + 1} of {inquiryTotalPages}</span>
          <button className="btn secondary" type="button" disabled={isLastInquiryPage} onClick={() => setInquiryPage((value) => value + 1)}>
            Next <ChevronRight size={18} />
          </button>
        </div>
      </section>
      <div className="toolbar">
        <h2>Properties</h2>
      </div>
      {deleteError && <p className="error" style={{ marginBottom: 18 }}><AlertCircle size={18} /> {deleteError}</p>}
      <section className="grid">
        {properties.map((property) => (
          <article className="card" key={property.id}>
            <img className="image" src={property.imageUrl || 'https://images.unsplash.com/photo-1600585154526-990dced4db0d?auto=format&fit=crop&w=900&q=80'} alt="" />
            <div className="card-body">
              <strong>{property.title}</strong>
              <span>{property.city}, {property.state}</span>
              <span>{property.featured ? 'Featured' : 'Standard'}</span>
              <button className="btn danger" type="button" disabled={remove.isLoading} onClick={() => onDelete(property)}>
                <Trash2 size={18} /> {remove.isLoading && remove.variables === property.id ? 'Deleting...' : 'Delete'}
              </button>
            </div>
          </article>
        ))}
      </section>
      <div className="toolbar" style={{ marginTop: 18 }}>
        <button className="btn secondary" type="button" disabled={isFirstPage} onClick={() => setPage((value) => Math.max(0, value - 1))}>
          <ChevronLeft size={18} /> Previous
        </button>
        <span>Page {page + 1} of {totalPages}</span>
        <button className="btn secondary" type="button" disabled={isLastPage} onClick={() => setPage((value) => value + 1)}>
          Next <ChevronRight size={18} />
        </button>
      </div>
      {open && (
        <div className="modal-backdrop">
          <section className="modal">
            <div className="toolbar">
              <h2>Create property</h2>
              <button className="btn icon secondary" onClick={() => { setOpen(false); setCreated(null); setUploadError(''); setPreviews((items) => { items.forEach((item) => URL.revokeObjectURL(item.url)); return []; }); }}><X size={18} /></button>
            </div>
            {!created ? (
              <form className="form-grid" onSubmit={handleSubmit(onSubmit, () => setFormError('Fill the required fields: title, price, address, city, and state.'))}>
                {formError && <p className="error span-2"><AlertCircle size={18} /> {formError}</p>}
                <label>Property type<select {...register('propertyType')}><option>HOUSE</option><option>CONDO</option><option>TOWNHOUSE</option><option>APARTMENT</option><option>LAND</option><option>COMMERCIAL</option></select></label>
                <label>Listing type<select {...register('listingType')}><option>SALE</option><option>RENT</option></select></label>
                {fields.map(([name, label, type, required]) => (
                  <label key={name}>
                    {label}{required ? ' *' : ''}
                    <input type={type} step={type === 'number' ? 'any' : undefined} {...register(name, { required, ...(validationRules[name] || {}) })} />
                    {errors[name] && <span className="field-error">{errors[name].message || 'Required'}</span>}
                  </label>
                ))}
                <label className="span-2">Description<textarea rows="4" {...register('description')} /></label>
                <label>Featured<select {...register('featured')}><option value="false">No</option><option value="true">Yes</option></select></label>
                <button className="btn span-2" type="submit" disabled={create.isLoading}>{create.isLoading ? 'Creating...' : 'Create property'}</button>
              </form>
            ) : (
              <div className="card-body">
                <h3>{created.title}</h3>
                {created.images?.length > 0 && (
                  <div className="grid">
                    {created.images.map((image) => (
                      <img className="image" src={image} alt={created.title} key={image} />
                    ))}
                  </div>
                )}
                {uploadError && <p className="error"><AlertCircle size={18} /> {uploadError}</p>}
                <label className="btn secondary">
                  <ImagePlus size={18} /> Select images
                  <input hidden type="file" accept="image/jpeg,image/png,image/webp" multiple onChange={onImages} />
                </label>
                {previews.length > 0 && (
                  <>
                    <div className="toolbar">
                      <strong>{previews.length} image{previews.length === 1 ? '' : 's'} ready</strong>
                      <button className="btn" type="button" disabled={uploading} onClick={confirmUpload}>
                        <ImagePlus size={18} /> {uploading ? 'Uploading...' : 'Confirm upload'}
                      </button>
                    </div>
                    <div className="grid">
                      {previews.map((preview) => (
                        <div className="card" key={preview.name}>
                          <img className="image" src={preview.url} alt={preview.name} />
                          <div className="card-body">
                            <button className="btn secondary" type="button" disabled={uploading} onClick={() => setPreviews((items) => {
                              const removed = items.find((item) => item.name === preview.name);
                              if (removed) URL.revokeObjectURL(removed.url);
                              return items.filter((item) => item.name !== preview.name);
                            })}>Remove</button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </>
                )}
              </div>
            )}
          </section>
        </div>
      )}
    </main>
  );
}
