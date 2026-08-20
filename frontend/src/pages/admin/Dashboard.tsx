import React, { useEffect, useState } from 'react';
import AdminLayout from '../../components/admin/AdminLayout';
import { Users, UserCheck, UserX, Armchair, CheckCircle } from 'lucide-react';
import api from '../../services/api';
import { DashboardStats, Seat, AuditLog } from '../../types';

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentSeats, setRecentSeats] = useState<Seat[]>([]);
  const [recentActivity, setRecentActivity] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [statsRes, seatsRes, activityRes] = await Promise.all([
        api.get('/api/dashboard/stats'),
        api.get('/api/seats?status=ASSIGNED'),
        api.get('/api/audit-logs?limit=10')
      ]);
      
      setStats(statsRes.data);
      setRecentSeats(seatsRes.data.slice(0, 5));
      setRecentActivity(activityRes.data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <AdminLayout>
        <div className="p-6 flex items-center justify-center">
          <div className="text-slate-600">Loading...</div>
        </div>
      </AdminLayout>
    );
  }

  return (
    <AdminLayout>
      <div className="p-6">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
          <p className="text-slate-600 mt-1">Overview of office seating and employee assignments</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-slate-600">Total Employees</span>
              <Users className="w-5 h-5 text-blue-600" />
            </div>
            <p className="text-2xl font-bold text-slate-900">{stats?.total_employees || 0}</p>
          </div>

          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-slate-600">Assigned</span>
              <UserCheck className="w-5 h-5 text-green-600" />
            </div>
            <p className="text-2xl font-bold text-slate-900">{stats?.assigned_employees || 0}</p>
          </div>

          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-slate-600">Unassigned</span>
              <UserX className="w-5 h-5 text-amber-600" />
            </div>
            <p className="text-2xl font-bold text-slate-900">{stats?.unassigned_employees || 0}</p>
          </div>

          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-slate-600">Total Seats</span>
              <Armchair className="w-5 h-5 text-indigo-600" />
            </div>
            <p className="text-2xl font-bold text-slate-900">{stats?.total_seats || 0}</p>
          </div>

          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-slate-600">Available Seats</span>
              <CheckCircle className="w-5 h-5 text-teal-600" />
            </div>
            <p className="text-2xl font-bold text-slate-900">{stats?.available_seats || 0}</p>
          </div>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Recent Seat Assignments */}
          <div className="lg:col-span-2 bg-white rounded-lg border border-slate-200">
            <div className="p-5 border-b border-slate-200">
              <h2 className="text-lg font-semibold text-slate-900">Recent Seat Assignments</h2>
            </div>
            <div className="p-5">
              {recentSeats.length === 0 ? (
                <p className="text-slate-500 text-sm text-center py-8">No seat assignments yet</p>
              ) : (
                <div className="space-y-3">
                  {recentSeats.map((seat) => (
                    <div key={seat.id} className="flex items-center justify-between p-3 bg-slate-50 rounded-lg">
                      <div className="flex items-center space-x-3">
                        <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                          <Armchair className="w-5 h-5 text-blue-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-slate-900">{seat.employee?.name}</p>
                          <p className="text-xs text-slate-500">{seat.employee?.department}</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-sm font-semibold text-slate-900">{seat.seat_number}</p>
                        <p className="text-xs text-slate-500">Floor {seat.floor}, Zone {seat.zone}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-lg border border-slate-200">
            <div className="p-5 border-b border-slate-200">
              <h2 className="text-lg font-semibold text-slate-900">Recent Activity</h2>
            </div>
            <div className="p-5">
              {recentActivity.length === 0 ? (
                <p className="text-slate-500 text-sm text-center py-8">No recent activity</p>
              ) : (
                <div className="space-y-4">
                  {recentActivity.map((log) => (
                    <div key={log.id} className="flex">
                      <div className="flex-shrink-0 w-2 h-2 bg-blue-500 rounded-full mt-2"></div>
                      <div className="ml-3 flex-1">
                        <p className="text-sm text-slate-900">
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
                        <p className="text-xs text-slate-500 mt-1">
                          {new Date(log.created_at).toLocaleString()} • {log.source === 'AI_ASSISTANT' ? '🤖 AI' : '👤 Admin'}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </AdminLayout>
  );
};

export default Dashboard;
