import React, { useEffect, useState } from 'react';
import EmployeeLayout from '../../components/employee/EmployeeLayout';
import { History as HistoryIcon } from 'lucide-react';
import api from '../../services/api';
import { AuditLog } from '../../types';

const History: React.FC = () => {
  const [history, setHistory] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await api.get('/api/employee/seat-history');
      setHistory(response.data);
    } catch (error) {
      console.error('Error fetching history:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <EmployeeLayout>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Seat History</h1>
          <p className="text-slate-600 mt-1">Your seating assignment history</p>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 p-6">
          {loading ? (
            <div className="text-center py-8 text-slate-500">Loading...</div>
          ) : history.length === 0 ? (
            <div className="text-center py-12">
              <HistoryIcon className="w-12 h-12 text-slate-300 mx-auto mb-4" />
              <p className="text-slate-500">No seat history yet</p>
            </div>
          ) : (
            <div className="space-y-4">
              {history.map(log => (
                <div key={log.id} className="flex border-b border-slate-100 last:border-0 pb-4 last:pb-0">
                  <div className="flex-shrink-0 w-2 h-2 bg-blue-500 rounded-full mt-2" />
                  <div className="ml-4 flex-1">
                    <p className="text-sm font-medium text-slate-900">{log.action}</p>
                    <p className="text-sm text-slate-600 mt-1">
                      {log.from_seat && log.to_seat && (
                        <>Moved from <span className="font-medium">{log.from_seat}</span> to <span className="font-medium">{log.to_seat}</span></>
                      )}
                      {!log.from_seat && log.to_seat && (
                        <>Assigned to <span className="font-medium">{log.to_seat}</span></>
                      )}
                      {log.from_seat && !log.to_seat && (
                        <>Unassigned from <span className="font-medium">{log.from_seat}</span></>
                      )}
                    </p>
                    <div className="flex items-center gap-2 mt-2 text-xs text-slate-500">
                      <span>{new Date(log.created_at).toLocaleString()}</span>
                      <span>•</span>
                      <span>By {log.performed_by}</span>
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

export default History;
