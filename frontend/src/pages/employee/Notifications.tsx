import React, { useEffect, useState } from 'react';
import EmployeeLayout from '../../components/employee/EmployeeLayout';
import { Bell } from 'lucide-react';
import api from '../../services/api';
import { Notification } from '../../types';

const Notifications: React.FC = () => {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    try {
      const response = await api.get('/api/notifications');
      setNotifications(response.data);
    } catch (error) {
      console.error('Error fetching notifications:', error);
    } finally {
      setLoading(false);
    }
  };

  const markAsRead = async (id: number) => {
    try {
      await api.patch(`/api/notifications/${id}/read`);
      setNotifications(prev =>
        prev.map(n => n.id === id ? { ...n, is_read: true } : n)
      );
    } catch (error) {
      console.error('Error marking notification as read:', error);
    }
  };

  return (
    <EmployeeLayout>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Notifications</h1>
          <p className="text-slate-600 mt-1">Your seating updates and alerts</p>
        </div>

        <div className="bg-white rounded-lg border border-slate-200">
          {loading ? (
            <div className="p-8 text-center text-slate-500">Loading...</div>
          ) : notifications.length === 0 ? (
            <div className="p-12 text-center">
              <Bell className="w-12 h-12 text-slate-300 mx-auto mb-4" />
              <p className="text-slate-500">No notifications yet</p>
            </div>
          ) : (
            <div className="divide-y divide-slate-200">
              {notifications.map(notif => (
                <div
                  key={notif.id}
                  onClick={() => !notif.is_read && markAsRead(notif.id)}
                  className={`p-5 cursor-pointer transition ${
                    notif.is_read ? 'bg-white' : 'bg-blue-50 hover:bg-blue-100'
                  }`}
                >
                  <div className="flex items-start">
                    <div className={`flex-shrink-0 w-2 h-2 rounded-full mt-2 ${
                      notif.is_read ? 'bg-slate-300' : 'bg-blue-600'
                    }`} />
                    <div className="ml-4 flex-1">
                      <h3 className="text-sm font-semibold text-slate-900">{notif.title}</h3>
                      <p className="text-sm text-slate-600 mt-1">{notif.message}</p>
                      <p className="text-xs text-slate-500 mt-2">
                        {new Date(notif.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </EmployeeLayout>
  );
};

export default Notifications;
