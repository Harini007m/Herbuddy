'use client';

import { useState, useEffect, useRef } from 'react';
import AuthGuard from '../../components/AuthGuard';
import { api } from '../../utils/api';

function AssistantContent() {
  const [conversations, setConversations] = useState([]);
  const [activeConvId, setActiveConvId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [conLoading, setConLoading] = useState(true);

  const messagesEndRef = useRef(null);

  // Suggestions to display when message list is empty
  const suggestions = [
    "Why am I cramping more this month?",
    "What does my PCOS risk result mean?",
    "Why do I feel tired in the luteal phase?",
    "Suggest wellness tips for cramps."
  ];

  useEffect(() => {
    async function loadConversations() {
      try {
        const convs = await api.getConversations();
        setConversations(convs);
        if (convs.length > 0) {
          setActiveConvId(convs[0].id);
        } else {
          // Create default conversation if none exist
          const newConv = await api.createConversation();
          setConversations([newConv]);
          setActiveConvId(newConv.id);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setConLoading(false);
      }
    }
    loadConversations();
  }, []);

  useEffect(() => {
    async function loadMessages() {
      if (!activeConvId) return;
      setLoading(true);
      try {
        const msgs = await api.getMessages(activeConvId);
        setMessages(msgs);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadMessages();
  }, [activeConvId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (textToSend) => {
    const messageText = textToSend || input;
    if (!messageText.trim() || !activeConvId) return;

    setInput('');
    // Optimistic User Message update
    const userMsg = { id: Date.now().toString(), role: 'user', content: messageText, created_at: new Date().toISOString() };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const response = await api.sendMessage(activeConvId, messageText);
      setMessages((prev) => [...prev, response]);
      
      // Update local conversation title if it was first message
      if (messages.length === 0) {
        const updatedConvs = await api.getConversations();
        setConversations(updatedConvs);
      }
    } catch (err) {
      alert(err.message || 'Error communicating with assistant');
    } finally {
      setLoading(false);
    }
  };

  const handleNewChat = async () => {
    try {
      const newConv = await api.createConversation();
      setConversations([newConv, ...conversations]);
      setActiveConvId(newConv.id);
    } catch (err) {
      alert(err.message || 'Error starting new chat');
    }
  };

  const handleDeleteChat = async () => {
    if (!activeConvId) return;
    if (!confirm('Clear all messages and delete this chat session?')) return;

    try {
      await api.deleteConversation(activeConvId);
      const remaining = conversations.filter(c => c.id !== activeConvId);
      setConversations(remaining);
      if (remaining.length > 0) {
        setActiveConvId(remaining[0].id);
      } else {
        const newConv = await api.createConversation();
        setConversations([newConv]);
        setActiveConvId(newConv.id);
      }
    } catch (err) {
      alert(err.message || 'Error deleting session');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 120px)' }}>
      
      {/* Chat Control Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingBottom: '12px', borderBottom: '1px solid var(--color-line)', marginBottom: '12px' }}>
        <div>
          <h1 style={{ fontSize: '24px', margin: 0 }}>Ask HERBUDDY</h1>
          <p style={{ fontSize: '12px', color: 'var(--color-ink-muted)' }}>Safe, personal wellness companion</p>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          <button onClick={handleNewChat} style={{ border: '1px solid var(--color-line)', background: 'var(--color-surface)', color: 'var(--color-accent-action)', padding: '6px 10px', borderRadius: '8px', cursor: 'pointer', fontSize: '12px', fontWeight: '600' }}>
            + New
          </button>
          <button onClick={handleDeleteChat} style={{ border: '1px solid var(--color-phase-menstrual)', background: 'transparent', color: 'var(--color-phase-menstrual)', padding: '6px 10px', borderRadius: '8px', cursor: 'pointer', fontSize: '12px', fontWeight: '600' }}>
            Clear
          </button>
        </div>
      </div>

      {/* Conversation selector if there are multiple */}
      {conversations.length > 1 && (
        <div style={{ display: 'flex', gap: '8px', overflowX: 'auto', paddingBottom: '8px', marginBottom: '8px' }}>
          {conversations.map((c) => (
            <span
              key={c.id}
              onClick={() => setActiveConvId(c.id)}
              style={{
                fontSize: '12px',
                padding: '6px 12px',
                background: activeConvId === c.id ? 'var(--color-accent-action)' : 'var(--color-surface)',
                color: activeConvId === c.id ? '#FFFFFF' : 'var(--color-ink-muted)',
                border: '1px solid var(--color-line)',
                borderRadius: '16px',
                whiteSpace: 'nowrap',
                cursor: 'pointer'
              }}
            >
              {c.title || 'Chat'}
            </span>
          ))}
        </div>
      )}

      {/* Chat Messages area */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '10px 0', display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {conLoading ? (
          <div style={{ display: 'flex', justifyContent: 'center', margin: 'auto' }}>
            <div className="rotating-arc" style={{ width: '30px', height: '30px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
          </div>
        ) : messages.length === 0 ? (
          <div style={{ margin: 'auto', textAlign: 'center', padding: '0 20px', maxWidth: '360px' }}>
            <p style={{ color: 'var(--color-ink-muted)', fontSize: '14px', marginBottom: '20px' }}>
              Ask me about period symptoms, cycle phases, or explain the risk indicators shown on your Insights screen.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {suggestions.map((sug, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSend(sug)}
                  style={{
                    padding: '10px 14px',
                    backgroundColor: 'var(--color-surface)',
                    border: '1px solid var(--color-line)',
                    borderRadius: '12px',
                    color: 'var(--color-ink)',
                    fontSize: '13px',
                    cursor: 'pointer',
                    textAlign: 'left',
                    transition: 'background-color 0.2s'
                  }}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#FAF7F4'}
                  onMouseOut={(e) => e.target.style.backgroundColor = 'var(--color-surface)'}
                >
                  {sug}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map((m) => {
              const isUser = m.role === 'user';
              const isRedFlag = m.role === 'system_redflag';
              
              return (
                <div
                  key={m.id}
                  style={{
                    alignSelf: isUser ? 'flex-end' : 'flex-start',
                    maxWidth: '85%',
                    backgroundColor: isUser ? 'var(--color-accent-action)' : isRedFlag ? 'rgba(176,82,74,0.06)' : 'var(--color-surface)',
                    color: isUser ? '#FFFFFF' : 'var(--color-ink)',
                    padding: '12px 16px',
                    borderRadius: isUser ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                    border: isUser ? 'none' : isRedFlag ? '1px solid var(--color-phase-menstrual)' : '1px solid var(--color-line)',
                    boxShadow: '0 1px 2px rgba(0,0,0,0.02)',
                    fontSize: '14px',
                    lineHeight: '1.4',
                    whiteSpace: 'pre-line'
                  }}
                >
                  {m.content}
                </div>
              );
            })}
            {loading && (
              <div style={{ alignSelf: 'flex-start', display: 'flex', alignItems: 'center', gap: '8px', padding: '12px 16px', backgroundColor: 'var(--color-surface)', border: '1px solid var(--color-line)', borderRadius: '16px 16px 16px 4px' }}>
                <div className="rotating-arc" style={{ width: '16px', height: '16px', border: '2px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
                <span style={{ fontSize: '12px', color: 'var(--color-ink-muted)' }}>Thinking...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Input box */}
      <form
        onSubmit={(e) => { e.preventDefault(); handleSend(); }}
        style={{ display: 'flex', gap: '8px', padding: '10px 0', borderTop: '1px solid var(--color-line)', backgroundColor: 'var(--color-base)' }}
      >
        <input
          type="text"
          className="text-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          disabled={loading}
          style={{ flex: 1, margin: 0 }}
        />
        <button type="submit" className="btn" disabled={loading} style={{ width: 'auto', padding: '0 20px', borderRadius: '12px' }}>
          Send
        </button>
      </form>
    </div>
  );
}

export default function Assistant() {
  return (
    <AuthGuard>
      <AssistantContent />
    </AuthGuard>
  );
}
