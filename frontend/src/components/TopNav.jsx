import React from 'react';
import { Search, Bell, User, HelpCircle, CheckCircle } from 'lucide-react';

export default function TopNav({ searchQuery, onSearchChange, activeTabLabel = 'Dashboard' }) {
  return (
    <header style={{
      height: '56px',
      backgroundColor: 'var(--bg-surface)',
      borderBottom: '1px solid var(--border-subtle)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '0 24px',
      position: 'sticky',
      top: 0,
      zIndex: 40,
    }}>
      {/* Current Page Title */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <h2 style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)' }}>
          {activeTabLabel}
        </h2>
        <span style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '4px',
          fontSize: '0.6875rem',
          color: 'var(--success-text)',
          backgroundColor: 'var(--success-subtle)',
          padding: '2px 8px',
          borderRadius: 'var(--radius-sm)',
          fontWeight: 500,
        }}>
          <CheckCircle size={12} /> System Operational
        </span>
      </div>

      {/* Global Search & User Profile Controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        
        {/* Global Search Bar */}
        <div style={{ position: 'relative', width: '280px' }}>
          <Search size={14} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
          <input
            type="text"
            placeholder="Search tickets, requests, KB docs..."
            value={searchQuery}
            onChange={e => onSearchChange(e.target.value)}
            className="saas-input"
            style={{ paddingLeft: '32px', height: '34px', fontSize: '0.8125rem' }}
          />
        </div>

        {/* Notifications & Help Icons */}
        <button
          title="Notifications"
          style={{
            background: 'none',
            border: 'none',
            color: 'var(--text-muted)',
            cursor: 'pointer',
            padding: '6px',
            borderRadius: 'var(--radius-sm)',
          }}
          onMouseEnter={e => e.currentTarget.style.color = 'var(--text-primary)'}
          onMouseLeave={e => e.currentTarget.style.color = 'var(--text-muted)'}
        >
          <Bell size={18} />
        </button>

        <button
          title="Documentation"
          style={{
            background: 'none',
            border: 'none',
            color: 'var(--text-muted)',
            cursor: 'pointer',
            padding: '6px',
            borderRadius: 'var(--radius-sm)',
          }}
          onMouseEnter={e => e.currentTarget.style.color = 'var(--text-primary)'}
          onMouseLeave={e => e.currentTarget.style.color = 'var(--text-muted)'}
        >
          <HelpCircle size={18} />
        </button>

        <div style={{ width: '1px', height: '20px', backgroundColor: 'var(--border-subtle)' }} />

        {/* User Profile Badge */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
          <div style={{
            width: '28px',
            height: '28px',
            borderRadius: 'var(--radius-full)',
            backgroundColor: 'var(--bg-subtle)',
            border: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'var(--text-secondary)',
            fontWeight: 600,
            fontSize: '0.75rem',
          }}>
            AD
          </div>
          <div style={{ fontSize: '0.8125rem', fontWeight: 500, color: 'var(--text-primary)' }}>
            Alex Admin
          </div>
        </div>

      </div>
    </header>
  );
}
