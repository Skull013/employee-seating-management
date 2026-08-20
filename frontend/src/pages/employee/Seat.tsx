import React, { useEffect, useState } from 'react';
import EmployeeLayout from '../../components/employee/EmployeeLayout';
import { Armchair, MapPin, Building } from 'lucide-react';
import api from '../../services/api';
import { Employee } from '../../types';

const Seat: React.FC = () => {
  const [employee, setEmployee] = useState<Employee | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchEmployee();
  }, []);

  const fetchEmployee = async () => {
    try {
      const response = await api.get('/api/employee/me');
      setEmployee(response.data);
    } catch (error) {
      console.error('Error fetching employee:', error);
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
          <h1 className="text-2xl font-bold text-slate-900">My Seat</h1>
          <p className="text-slate-600 mt-1">Your current office seat details</p>
        </div>

        {employee?.current_seat ? (
          <div className="max-w-2xl">
            <div className="bg-white rounded-lg border border-slate-200 p-8">
              <div className="flex items-center justify-between mb-6 pb-6 border-b border-slate-200">
                <div>
                  <h2 className="text-3xl font-bold text-slate-900">{employee.current_seat.seat_number}</h2>
                  <p className="text-slate-600 mt-1">Your assigned seat</p>
                </div>
                <div className="w-20 h-20 bg-blue-100 rounded-xl flex items-center justify-center">
                  <Armchair className="w-10 h-10 text-blue-600" />
                </div>
              </div>

              <div className="space-y-4">
                <div className="flex items-center">
                  <Building className="w-5 h-5 text-slate-400 mr-3" />
                  <div>
                    <p className="text-sm text-slate-500">Floor</p>
                    <p className="text-base font-medium text-slate-900">Floor {employee.current_seat.floor}</p>
                  </div>
                </div>

                <div className="flex items-center">
                  <MapPin className="w-5 h-5 text-slate-400 mr-3" />
                  <div>
                    <p className="text-sm text-slate-500">Zone</p>
                    <p className="text-base font-medium text-slate-900">Zone {employee.current_seat.zone}</p>
                  </div>
                </div>
              </div>

              <div className="mt-6 pt-6 border-t border-slate-200">
                <p className="text-xs text-slate-500">
                  If you need to change your seat, please contact your administrator or use the AI Assistant.
                </p>
              </div>
            </div>
          </div>
        ) : (
          <div className="max-w-2xl bg-white rounded-lg border border-slate-200 p-12 text-center">
            <Armchair className="w-16 h-16 text-slate-300 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-slate-900 mb-2">No Seat Assigned</h3>
            <p className="text-slate-600">You don't have a seat assigned yet. Please contact your administrator.</p>
          </div>
        )}
      </div>
    </EmployeeLayout>
  );
};

export default Seat;
