import { useState, useEffect } from 'react';
import api from '../services/api';

export default function NotificationBell() {
  const [notifications, setNotifications] = useState<any[]>([]);
  const [showDropdown, setShowDropdown] = useState(false);

  const fetchNotifs = async () => {
    try {
      const resp = await api.get('/audit/notifications');
      setNotifications(resp.data);
    } catch (e) {
      console.error('Failed to fetch notifications', e);
    }
  };

  useEffect(() => {
    fetchNotifs();
    const interval = setInterval(fetchNotifs, 15000); // poll every 15s
    return () => clearInterval(interval);
  }, []);

  const unreadCount = notifications.filter(n => !n.is_read).length;

  const markRead = async (id: string) => {
    try {
      await api.post(`/audit/notifications/${id}/read`);
      fetchNotifs();
    } catch (e) {
      console.error(e);
    }
  };

  const clearAll = async () => {
    const unread = notifications.filter(n => !n.is_read);
    // Optimistic UI update
    setNotifications(notifications.map(n => ({ ...n, is_read: true })));
    try {
      await Promise.all(unread.map(n => api.post(`/audit/notifications/${n.id}/read`)));
      fetchNotifs();
    } catch (e) {
      console.error('Failed to clear notifications', e);
    }
  };

  return (
    <div style={{ position: 'relative', display: 'inline-block' }}>
      <button 
        className="btn btn-outline" 
        style={{ padding: '0.5rem 1rem', borderRadius: '20px' }}
        onClick={() => setShowDropdown(!showDropdown)}
      >
        🔔 Notifications
        {unreadCount > 0 && (
          <span style={{
            background: 'var(--danger)',
            color: 'white',
            borderRadius: '50%',
            padding: '2px 6px',
            fontSize: '0.8rem',
            marginLeft: '8px'
          }}>
            {unreadCount}
          </span>
        )}
      </button>

      {showDropdown && (
        <div className="glass-card" style={{
          position: 'absolute',
          top: '120%',
          right: 0,
          width: '350px',
          maxHeight: '400px',
          overflowY: 'auto',
          zIndex: 1000,
          padding: '1rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '0.5rem'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h4 style={{ margin: 0 }}>Recent Alerts</h4>
            {unreadCount > 0 && (
              <button 
                className="btn btn-outline" 
                style={{ fontSize: '0.75rem', padding: '0.25rem 0.5rem' }}
                onClick={clearAll}
              >
                Clear All
              </button>
            )}
          </div>
          {notifications.length === 0 ? (
            <p style={{ color: 'rgba(255,255,255,0.5)', margin: 0 }}>No notifications.</p>
          ) : (
            notifications.map(n => (
              <div 
                key={n.id} 
                style={{
                  padding: '0.75rem',
                  background: n.is_read ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.1)',
                  borderRadius: '6px',
                  borderLeft: n.is_read ? 'none' : '3px solid var(--accent)',
                  cursor: 'pointer'
                }}
                onClick={() => {
                  if (!n.is_read) markRead(n.id);
                }}
              >
                <div style={{ fontSize: '0.9rem' }}>{n.message}</div>
                <div style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.5)', marginTop: '4px' }}>
                  {new Date(n.created_at).toLocaleString()}
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
