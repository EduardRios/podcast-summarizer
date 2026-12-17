import React, { useState } from 'react';

export default function InputForm({ onSubmit }) {
  const [url, setUrl] = useState('');

  const handleSubmit = e => {
    e.preventDefault();
    if (!url.trim()) return;
    onSubmit(url);
  };

  return (
    <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '8px', marginTop: '16px' }}>
      <input
        type="text"
        placeholder="Paste YouTube podcast URL"
        value={url}
        onChange={e => setUrl(e.target.value)}
        style={{
          flex: 1,
          padding: '8px',
          borderRadius: '4px',
          border: '1px solid #ccc'
        }}
      />
      <button

        type="submit"
        style={{
          padding: '8px 16px',
          borderRadius: '4px',
          border: 'none',
          backgroundColor: '#3182ce',
          color: 'white',
          cursor: 'pointer'
        }}
      >
        Generate
      </button>
    </form>
  );
}
