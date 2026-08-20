import React from 'react';
import AdminLayout from '../../components/admin/AdminLayout';
import { Bell } from 'lucide-react';

const Notifications: React.FC = () => {
  return (
    <AdminLayout>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Notifications</h1>
          <p className="text-slate-600 mt-1">System notifications and alerts</p>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 p-12 text-center">
          <Bell className="w-12 h-12 text-slate-300 mx-auto mb-4" />
          <p className="text-slate-500">No notifications</p>
        </div>
      </div>
    </AdminLayout>
  );
};

export default Notifications;
