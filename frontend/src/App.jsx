// ...existing code...
import React, { useEffect, useState } from 'react';
import axios from 'axios';

export default function App() {
  const [tickets, setTickets] = useState([]);
  const [title, setTitle] = useState('');
  const [desc, setDesc] = useState('');

  useEffect(() => {
    fetchTickets();
  }, []);

  async function fetchTickets() {
    try {
      const r = await axios.get('/api/tickets');
      setTickets(r.data);
    } catch (err) {
      // ignore
    }
  }

  async function submit(e) {
    e.preventDefault();
    try {
      await axios.post('/api/tickets', { title, description: desc });
      setTitle('');
      setDesc('');
      fetchTickets();
    } catch (err) {
      // ignore
    }
  }

  return (
    <div style={{ maxWidth: 800, margin: '40px auto', fontFamily: 'Segoe UI' }}>
      <h1>Ticket Classifier</h1>
      <form onSubmit={submit} style={{ marginBottom: 20 }}>
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Title"
          required
          style={{ width: '100%', padding: 8, marginBottom: 8 }}
        />
        <textarea
          value={desc}
          onChange={(e) => setDesc(e.target.value)}
          placeholder="Description"
          required
          style={{ width: '100%', padding: 8, marginBottom: 8 }}
        />
        <button type="submit">Submit</button>
      </form>

      <div>
        {tickets.map((t) => (
          <div key={t.id} style={{ border: '1px solid #ddd', padding: 12, marginBottom: 8 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <div>
                <strong>{t.title}</strong>
                <div style={{ color: '#666' }}>{t.description}</div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div>Category: {t.category || '-'}</div>
                <div>Priority: {t.priority || '-'}</div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
// ...existing code...