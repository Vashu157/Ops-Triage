import React, { useState } from 'react';
import { Ticket, Search, Filter, Clock, User, CheckCircle2, ChevronRight, X, MessageSquare, AlertCircle } from 'lucide-react';

export default function TicketDeskView({ tickets = [], requests = [], globalSearch = '' }) {
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [priorityFilter, setPriorityFilter] = useState('all');

  const effectiveSearch = globalSearch || search;

  const filteredTickets = tickets.filter(t => {
    const matchesSearch = t.title.toLowerCase().includes(effectiveSearch.toLowerCase()) || String(t.id).includes(effectiveSearch);
    const matchesStatus = statusFilter === 'all' || t.status === statusFilter;
    const matchesPriority = priorityFilter === 'all' || t.priority === priorityFilter;
    return matchesSearch && matchesStatus && matchesPriority;
  });

  return (
    <div style={{ display: 'flex', gap: '20px', position: 'relative', minHeight: 'calc(100vh - 120px)' }}>
      
      {/* Main Ticket Table Card */}
      <div className="saas-card" style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '20px' }}>
        
        {/* Header & Controls */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '12px' }}>
          <div>
            <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              Service Desk Tickets
            </h2>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              SQLite backed • Managed via MCP Server tools
            </div>
          </div>

          {/* Search & Filters */}
          <div style={{ display: 'flex', gap: '8px' }}>
            <div style={{ position: 'relative', width: '220px' }}>
              <Search size={14} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
              <input
                type="text"
                placeholder="Filter tickets..."
                value={search}
                onChange={e => setSearch(e.target.value)}
                className="saas-input"
                style={{ paddingLeft: '30px', height: '32px', fontSize: '0.8125rem' }}
              />
            </div>

            <select
              value={statusFilter}
              onChange={e => setStatusFilter(e.target.value)}
              className="saas-input"
              style={{ width: '130px', height: '32px', fontSize: '0.8125rem' }}
            >
              <option value="all">All Statuses</option>
              <option value="open">Open</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
              <option value="closed">Closed</option>
            </select>

            <select
              value={priorityFilter}
              onChange={e => setPriorityFilter(e.target.value)}
              className="saas-input"
              style={{ width: '130px', height: '32px', fontSize: '0.8125rem' }}
            >
              <option value="all">All Priorities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </div>
        </div>

        {/* Table */}
        <div style={{ overflowX: 'auto', flex: 1 }}>
          <table className="saas-table">
            <thead>
              <tr>
                <th>Ticket ID</th>
                <th>Subject / Title</th>
                <th>Category</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Assigned Team</th>
                <th>Updated</th>
              </tr>
            </thead>
            <tbody>
              {filteredTickets.length === 0 ? (
                <tr>
                  <td colSpan="7" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-muted)' }}>
                    No tickets found matching current filters.
                  </td>
                </tr>
              ) : (
                filteredTickets.map(t => (
                  <tr
                    key={t.id}
                    onClick={() => setSelectedTicket(t)}
                    style={{
                      cursor: 'pointer',
                      backgroundColor: selectedTicket?.id === t.id ? 'var(--bg-active)' : 'transparent',
                    }}
                  >
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>#{t.id}</td>
                    <td style={{ fontWeight: 500 }}>{t.title}</td>
                    <td>
                      <span className={`saas-badge saas-badge-${t.category}`}>{t.category}</span>
                    </td>
                    <td>
                      <span style={{
                        fontWeight: 600,
                        color: t.priority === 'critical' ? 'var(--error)' : t.priority === 'high' ? 'var(--warning)' : 'var(--text-muted)'
                      }}>
                        {t.priority}
                      </span>
                    </td>
                    <td>
                      <span className={`saas-badge saas-badge-${t.status}`}>{t.status}</span>
                    </td>
                    <td style={{ color: 'var(--text-muted)' }}>{t.assignee || 'unassigned'}</td>
                    <td style={{ fontSize: '0.75rem', color: 'var(--text-disabled)' }}>
                      {new Date(t.updated_at || t.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

      </div>

      {/* Ticket Slide-over Detail Drawer (Jira Style) */}
      {selectedTicket && (
        <div className="saas-card" style={{ width: '380px', display: 'flex', flexDirection: 'column', padding: '20px', borderLeft: '1px solid var(--border-subtle)' }}>
          
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '12px', marginBottom: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Ticket size={18} color="var(--primary)" />
              <span style={{ fontWeight: 700, fontSize: '0.9375rem' }}>Ticket #{selectedTicket.id}</span>
            </div>

            <button onClick={() => setSelectedTicket(null)} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}>
              <X size={18} />
            </button>
          </div>

          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '16px' }}>
            
            <div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>Subject</div>
              <div style={{ fontSize: '0.9375rem', fontWeight: 600, color: 'var(--text-primary)', marginTop: '2px' }}>{selectedTicket.title}</div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', background: 'var(--bg-subtle)', padding: '12px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)' }}>
              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600 }}>STATUS</div>
                <span className={`saas-badge saas-badge-${selectedTicket.status}`} style={{ marginTop: '2px' }}>{selectedTicket.status}</span>
              </div>

              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600 }}>PRIORITY</div>
                <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: selectedTicket.priority === 'critical' ? 'var(--error)' : 'var(--text-primary)', marginTop: '2px' }}>
                  {selectedTicket.priority}
                </div>
              </div>

              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600 }}>CATEGORY</div>
                <span className={`saas-badge saas-badge-${selectedTicket.category}`} style={{ marginTop: '2px' }}>{selectedTicket.category}</span>
              </div>

              <div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600 }}>ASSIGNEE</div>
                <div style={{ fontSize: '0.8125rem', fontWeight: 500, color: 'var(--text-secondary)', marginTop: '2px' }}>{selectedTicket.assignee || 'Unassigned'}</div>
              </div>
            </div>

            <div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', marginBottom: '6px' }}>Description & AI Context</div>
              <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', backgroundColor: 'var(--bg-subtle)', padding: '10px 12px', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-subtle)', whiteSpace: 'pre-wrap', lineHeight: '1.4' }}>
                {selectedTicket.description}
              </div>
            </div>

            {selectedTicket.tags && (
              <div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', marginBottom: '6px' }}>Tags</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                  {selectedTicket.tags.split(',').map((tag, i) => (
                    <span key={i} className="saas-badge" style={{ backgroundColor: 'var(--bg-subtle)', border: '1px solid var(--border-subtle)', color: 'var(--text-secondary)' }}>
                      #{tag.trim()}
                    </span>
                  ))}
                </div>
              </div>
            )}

          </div>

        </div>
      )}

    </div>
  );
}
