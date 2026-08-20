import React, { useEffect, useState } from 'react';
import AdminLayout from '../../components/admin/AdminLayout';
import { Armchair, User } from 'lucide-react';
import api from '../../services/api';
import { Seat } from '../../types';

const Seating: React.FC = () => {
  const [seats, setSeats] = useState<Seat[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedFloor, setSelectedFloor] = useState<number>(1);

  useEffect(() => {
    fetchSeats();
  }, [selectedFloor]);

  const fetchSeats = async () => {
    try {
      const response = await api.get(`/api/seats?floor=${selectedFloor}`);
      setSeats(response.data);
    } catch (error) {
      console.error('Error fetching seats:', error);
    } finally {
      setLoading(false);
    }
  };

  const groupSeatsByZone = () => {
    const grouped: { [key: string]: Seat[] } = {};
    seats.forEach(seat => {
      if (!grouped[seat.zone]) {
        grouped[seat.zone] = [];
      }
      grouped[seat.zone].push(seat);
    });
    return grouped;
  };

  const groupedSeats = groupSeatsByZone();

  return (
    <AdminLayout>
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Office Seating</h1>
          <p className="text-slate-600 mt-1">Interactive seating map and management</p>
        </div>

        {/* Floor Selector */}
        <div className="mb-6 flex gap-2">
          {[1, 2].map(floor => (
            <button
              key={floor}
              onClick={() => setSelectedFloor(floor)}
              className={`px-4 py-2 rounded-lg font-medium transition ${
                selectedFloor === floor
                  ? 'bg-blue-600 text-white'
                  : 'bg-white text-slate-700 border border-slate-200 hover:bg-slate-50'
              }`}
            >
              Floor {floor}
            </button>
          ))}
        </div>

        {/* Seating Map */}
        {loading ? (
          <div className="text-center py-12">Loading...</div>
        ) : (
          <div className="space-y-6">
            {Object.entries(groupedSeats).map(([zone, zoneSeats]) => (
              <div key={zone} className="bg-white rounded-lg border border-slate-200 p-6">
                <h3 className="text-lg font-semibold text-slate-900 mb-4">Zone {zone}</h3>
                <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 xl:grid-cols-8 gap-3">
                  {zoneSeats.map(seat => (
                    <div
                      key={seat.id}
                      className={`p-3 rounded-lg border-2 transition cursor-pointer ${
                        seat.status === 'ASSIGNED'
                          ? 'border-blue-200 bg-blue-50 hover:border-blue-300'
                          : 'border-green-200 bg-green-50 hover:border-green-300'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-xs font-semibold text-slate-900">{seat.seat_number}</span>
                        {seat.status === 'ASSIGNED' ? (
                          <User className="w-4 h-4 text-blue-600" />
                        ) : (
                          <Armchair className="w-4 h-4 text-green-600" />
                        )}
                      </div>
                      {seat.employee ? (
                        <div>
                          <p className="text-xs font-medium text-slate-900 truncate">{seat.employee.name}</p>
                          <p className="text-xs text-slate-500 truncate">{seat.employee.department}</p>
                        </div>
                      ) : (
                        <p className="text-xs text-green-600 font-medium">Available</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AdminLayout>
  );
};

export default Seating;
