import React, { useEffect, useState } from 'react';
import AdminLayout from '../../components/admin/AdminLayout';
import { Activity as ActivityIcon } from 'lucide-react';
import api from '../../services/api';
import { AuditLog } from '../../types';

const Activity: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLogs();
  }, []);

  const fetchLogs = async () => {
    try {
      const response = await api.get('/api/audit-logs');
      setLogs(response.data);
    } catch (error) {
      console.error('Error fetching audit logs:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AdminLayout>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Activity Log</h1>
          <p className="text-slate-600 mt-1">Complete history of seating changes and assignments</p>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 p-6">
          {loading ? (
            <div className="text-center py-8 text-slate-500">Loading...</div>
          ) : logs.length === 0 ? (
            <div className="text-center py-8 text-slate-500">No activity yet</div>
          ) : (
            <div className="space-y-4">
              {logs.map(log => (
                <div key={log.id} className="flex border-b border-slate-100 last:border-0 pb-4 last:pb-0">
                  <div className="flex-shrink-0 w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                    <ActivityIcon className="w-5 h-5 text-blue-600" />
                  </div>
                  <div className="ml-4 flex-1">
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="text-sm font-medium text-slate-900">{log.action}</p>
                        <p className="text-sm text-slate-600 mt-1">
                          <span className="font-medium">{log.employee_name}</span>
                          {log.from_seat && log.to_seat && (
                            <> moved from <span className="font-medium">{log.from_seat}</span> to <span className="font-medium">{log.to_seat}</span></>
                          )}
                          {!log.from_seat && log.to_seat && (
                            <> assigned to <span className="font-medium">{log.to_seat}</span></>
                          )}
                          {log.from_seat && !log.to_seat && (
                            <> unassigned from <span className="font-medium">{log.from_seat}</span></>
                          )}
                        </p>
                        <div className="flex items-center gap-3 mt-2 text-xs text-slate-500">
                          <span>{new Date(log.created_at).toLocaleString()}</span>
                          <span>•</span>
                          <span>By {log.performed_by}</span>
                          <span>•</span>
                          <span className={`px-2 py-0.5 rounded ${
                            log.source === 'AI_ASSISTANT' ? 'bg-purple-100 text-purple-700' : 'bg-blue-100 text-blue-700'
                          }`}>
                            {log.source === 'AI_ASSISTANT' ? '🤖 AI Assistant' : '👤 Admin UI'}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </AdminLayout>
  );
};

export default Activity;
