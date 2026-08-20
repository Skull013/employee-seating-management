import React, { useEffect, useState } from 'react';
import EmployeeLayout from '../../components/employee/EmployeeLayout';
import { Armchair } from 'lucide-react';
import api from '../../services/api';
import { Employee, Notification } from '../../types';

const Dashboard: React.FC = () => {
  const [employee, setEmployee] = useState<Employee | null>(null);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [empRes, notifRes] = await Promise.all([
        api.get('/api/employee/me'),
        api.get('/api/notifications')
      ]);
      setEmployee(empRes.data);
      setNotifications(notifRes.data.filter((n: Notification) => !n.is_read).slice(0, 3));
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <EmployeeLayout>
        <div className="p-6 flex items-center justify-center">
          <div className="text-slate-600">Loading...</div>
        </div>
      </EmployeeLayout>
    );
  }

  return (
    <EmployeeLayout>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Welcome back, {employee?.name?.split(' ')[0]}!</h1>
          <p className="text-slate-600 mt-1">Here's your seating information</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Current Seat */}
          <div className="lg:col-span-2 bg-white rounded-lg border border-slate-200 p-6">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Your Current Seat</h2>
            {employee?.current_seat ? (
              <div className="bg-blue-50 border-2 border-blue-200 rounded-xl p-6">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <p className="text-3xl font-bold text-blue-900">{employee.current_seat.seat_number}</p>
                    <p className="text-sm text-blue-700 mt-1">Floor {employee.current_seat.floor}, Zone {employee.current_seat.zone}</p>
                  </div>
                  <Armchair className="w-16 h-16 text-blue-600" />
                </div>
                <div className="grid grid-cols-2 gap-4 pt-4 border-t border-blue-200">
                  <div>
                    <p className="text-xs text-blue-600 mb-1">Department</p>
                    <p className="text-sm font-medium text-blue-900">{employee.department}</p>
                  </div>
                  <div>
                    <p className="text-xs text-blue-600 mb-1">Designation</p>
                    <p className="text-sm font-medium text-blue-900">{employee.designation}</p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="bg-slate-50 border border-slate-200 rounded-xl p-8 text-center">
                <Armchair className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                <p className="text-slate-600">No seat assigned yet</p>
                <p className="text-sm text-slate-500 mt-1">Please contact your administrator</p>
              </div>
            )}
          </div>

          {/* Recent Notifications */}
          <div className="bg-white rounded-lg border border-slate-200 p-6">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Recent Notifications</h2>
            {notifications.length === 0 ? (
              <p className="text-sm text-slate-500 text-center py-8">No new notifications</p>
            ) : (
              <div className="space-y-3">
                {notifications.map(notif => (
                  <div key={notif.id} className="p-3 bg-slate-50 rounded-lg">
                    <p className="text-sm font-medium text-slate-900">{notif.title}</p>
                    <p className="text-xs text-slate-600 mt-1 line-clamp-2">{notif.message}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </EmployeeLayout>
  );
};

export default Dashboard;
