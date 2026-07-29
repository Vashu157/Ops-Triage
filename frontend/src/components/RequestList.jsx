import React, { useState } from 'react';
import { Search, Filter, Mail, MessageSquare, Code, Terminal, AlertCircle, CheckCircle2 } from 'lucide-react';

export default function RequestList({ requests = [], selectedId, onSelect }) {
  const [search, setSearch] = useState('');
  const [filterSource, setFilterSource] = useState('all');

  const filtered = requests.filter(r => {
    const matchesSearch = r.raw_input.toLowerCase().includes(search.toLowerCase()) || String(r.id).includes(search);
    const matchesSource = filterSource === 'all' || r.source === filterSource;
    return matchesSearch && matchesSource;
  });

  const getSourceIcon = (source) => {
    switch (source) {
      case 'email': return <Mail size={14} color="#60a5fa" />;
      case 'slack': return <MessageSquare size={14} color="#c084fc" />;
      case 'api': return <Code size={14} color="#34d399" />;
      default: return <Terminal size={14} color="#94a3b8" />;
    }
  };

  return (
    <div className="glass-panel" style={{ borderRadius: 'var(--radius-lg)', display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' }}>
      
      {/* Header & Controls */}
      <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border-color)', background: 'var(--bg-secondary)' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '12px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span>Incoming Requests Inbox</span>
          <span style={{ fontSize: '0.75rem', background: 'var(--bg-element)', padding: '2px 8px', borderRadius: 'var(--radius-full)', color: 'var(--text-secondary)' }}>
            {filtered.length} requests
          </span>
        </h3>

        <div style={{ display: 'flex', gap: '8px' }}>
          {/* Search Box */}
          <div style={{ position: 'relative', flex: 1 }}>
            <Search size={14} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              placeholder="Search requests..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{
                width: '100%',
                padding: '6px 10px 6px 30px',
                background: 'var(--bg-primary)',
                border: '1px solid var(--border-color)',
                borderRadius: 'var(--radius-sm)',
                color: 'var(--text-primary)',
                fontSize: '0.825rem',
                outline: 'none',
              }}
            />
          </div>

          {/* Source Filter Dropdown */}
          <select
            value={filterSource}
            onChange={e => setFilterSource(e.target.value)}
            style={{
              padding: '6px 10px',
              background: 'var(--bg-primary)',
              border: '1px solid var(--border-color)',
              borderRadius: 'var(--radius-sm)',
              color: 'var(--text-secondary)',
              fontSize: '0.825rem',
              outline: 'none',
              cursor: 'pointer',
            }}
          >
            <option value="all">All Sources</option>
            <option value="api">API</option>
            <option value="email">Email</option>
            <option value="slack">Slack</option>
            <option value="manual">Manual</option>
          </select>
        </div>
      </div>

      {/* List */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '8px' }}>
        {filtered.length === 0 ? (
          <div style={{ padding: '40px 20px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.875rem' }}>
            No requests matching filter.
          </div>
        ) : (
          filtered.map(req => {
            const isSelected = req.id === selectedId;
            const isEscalated = req.status === 'escalated';
            const dateStr = new Date(req.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

            return (
              <div
                key={req.id}
                onClick={() => onSelect(req.id)}
                style={{
                  padding: '12px 14px',
                  marginBottom: '6px',
                  borderRadius: 'var(--radius-md)',
                  background: isSelected ? 'var(--bg-element)' : 'transparent',
                  border: isSelected ? '1px solid var(--accent-blue)' : '1px solid transparent',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease',
                }}
                onMouseEnter={e => { if (!isSelected) e.currentTarget.style.background = 'var(--bg-card-hover)'; }}
                onMouseLeave={e => { if (!isSelected) e.currentTarget.style.background = 'transparent'; }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    {getSourceIcon(req.source)}
                    <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>#{req.id}</span>
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{dateStr}</span>
                    <span className={`badge badge-${req.status}`}>
                      {req.status}
                    </span>
                  </div>
                </div>

                <div style={{
                  fontSize: '0.85rem',
                  color: 'var(--text-primary)',
                  fontWeight: 400,
                  display: '-webkit-box',
                  WebkitLineClamp: 2,
                  WebkitBoxOrient: 'vertical',
                  overflow: 'hidden',
                  lineHeight: '1.35',
                }}>
                  {req.raw_input}
                </div>
              </div>
            );
          })
        )}
      </div>

    </div>
  );
}
