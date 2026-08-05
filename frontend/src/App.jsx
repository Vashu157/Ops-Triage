import React, { useState, useEffect } from 'react';
import { fetchRequests, fetchTickets } from './api';

import Sidebar from './components/Sidebar';
import TopNav from './components/TopNav';
import DashboardView from './components/DashboardView';
import SubmitComplaintView from './components/SubmitComplaintView';
import TicketDeskView from './components/TicketDeskView';
import ChatAssistantView from './components/ChatAssistantView';
import KnowledgeBaseView from './components/KnowledgeBaseView';
import AuditLogView from './components/AuditLogView';
import SettingsView from './components/SettingsView';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [searchQuery, setSearchQuery] = useState('');
  const [requests, setRequests] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      const [reqRes, tickRes] = await Promise.all([
        fetchRequests({ limit: 100 }),
        fetchTickets({ limit: 100 }),
      ]);
      setRequests(reqRes.items || []);
      setTickets(tickRes.items || []);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  // Poll every 5s for real-time background sync
  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  const openTicketsCount = tickets.filter(t => t.status === 'open' || t.status === 'in_progress').length;

  const tabLabels = {
    'dashboard': 'Service Desk Dashboard',
    'new-query': 'New Service Query',
    'tickets': 'Service Desk Tickets',
    'chat': 'Support Desk Chat Assistant',
    'kb': 'Knowledge Base Directory',
    'audit': 'History & Audit Logs',
    'settings': 'System Settings',
  };

  return (
    <div style={{ display: 'flex', minHeight: '100vh', backgroundColor: 'var(--bg-app)' }}>
      
      {/* Left Enterprise Navigation Sidebar */}
      <Sidebar
        activeTab={activeTab}
        onTabChange={tab => setActiveTab(tab)}
        openTicketsCount={openTicketsCount}
      />

      {/* Main Content Area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
        
        {/* Top Bar */}
        <TopNav
          searchQuery={searchQuery}
          onSearchChange={q => setSearchQuery(q)}
          activeTabLabel={tabLabels[activeTab] || 'Dashboard'}
        />

        {/* Dynamic View Surface */}
        <main style={{ flex: 1, padding: '24px', overflowY: 'auto' }}>
          
          {activeTab === 'dashboard' && (
            <DashboardView
              requests={requests}
              tickets={tickets}
              onNavigate={tab => setActiveTab(tab)}
            />
          )}

          {activeTab === 'new-query' && (
            <SubmitComplaintView
              onSubmitted={() => { loadData(); setActiveTab('tickets'); }}
            />
          )}

          {activeTab === 'tickets' && (
            <TicketDeskView
              tickets={tickets}
              requests={requests}
              globalSearch={searchQuery}
            />
          )}

          {activeTab === 'chat' && (
            <ChatAssistantView
              onTicketCreated={() => loadData()}
            />
          )}

          {activeTab === 'kb' && (
            <KnowledgeBaseView />
          )}

          {activeTab === 'audit' && (
            <AuditLogView requests={requests} />
          )}

          {activeTab === 'settings' && (
            <SettingsView />
          )}

        </main>
      </div>

    </div>
  );
}
