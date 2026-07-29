import React from 'react';
import { Inbox, AlertTriangle, Ticket, Clock } from 'lucide-react';

export default function MetricsBar({ requests = [], tickets = [] }) {
  const totalRequests = requests.length;
  const escalatedRequests = requests.filter(r => r.status === 'escalated' || r.status === 'failed').length;
  const escalationRate = totalRequests > 0 ? ((escalatedRequests / totalRequests) * 100).toFixed(1) : '0.0';
  
  const openTickets = tickets.filter(t => t.status === 'open' || t.status === 'in_progress').length;
  const criticalTickets = tickets.filter(t => t.priority === 'critical' && t.status !== 'closed').length;

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '16px', marginBottom: '24px' }}>
      
      {/* Metric 1: Total Requests */}
      <div className="glass-panel" style={{ padding: '18px 20px', borderRadius: 'var(--radius-md)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Total Ingested Requests</span>
          <div style={{ padding: '8px', borderRadius: 'var(--radius-sm)', background: 'rgba(59, 130, 246, 0.15)', color: 'var(--accent-blue)' }}>
            <Inbox size={18} />
          </div>
        </div>
        <div style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)' }}>{totalRequests}</div>
        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>Multi-agent triage active</div>
      </div>

      {/* Metric 2: Escalation Rate */}
      <div className="glass-panel" style={{ padding: '18px 20px', borderRadius: 'var(--radius-md)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Escalation Rate</span>
          <div style={{ padding: '8px', borderRadius: 'var(--radius-sm)', background: 'rgba(244, 63, 94, 0.15)', color: 'var(--accent-rose)' }}>
            <AlertTriangle size={18} />
          </div>
        </div>
        <div style={{ fontSize: '1.75rem', fontWeight: 700, color: Number(escalationRate) > 15 ? 'var(--accent-rose)' : 'var(--accent-emerald)' }}>
          {escalationRate}%
        </div>
        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>{escalatedRequests} requests required human review</div>
      </div>

      {/* Metric 3: Open Tickets */}
      <div className="glass-panel" style={{ padding: '18px 20px', borderRadius: 'var(--radius-md)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Active MCP Tickets</span>
          <div style={{ padding: '8px', borderRadius: 'var(--radius-sm)', background: 'rgba(139, 92, 246, 0.15)', color: 'var(--accent-purple)' }}>
            <Ticket size={18} />
          </div>
        </div>
        <div style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)' }}>{openTickets}</div>
        <div style={{ fontSize: '0.75rem', color: criticalTickets > 0 ? 'var(--accent-rose)' : 'var(--text-muted)', marginTop: '4px' }}>
          {criticalTickets > 0 ? `⚠️ ${criticalTickets} critical priority` : 'All priority levels operational'}
        </div>
      </div>

      {/* Metric 4: Avg Resolution Time */}
      <div className="glass-panel" style={{ padding: '18px 20px', borderRadius: 'var(--radius-md)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Avg Agent Trace Speed</span>
          <div style={{ padding: '8px', borderRadius: 'var(--radius-sm)', background: 'rgba(6, 182, 212, 0.15)', color: 'var(--accent-cyan)' }}>
            <Clock size={18} />
          </div>
        </div>
        <div style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>1.2s</div>
        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>LangGraph 5-node pipeline</div>
      </div>

    </div>
  );
}
