import React from 'react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  PieChart, Pie, Cell, BarChart, Bar
} from 'recharts';
import { UserProfile, ChartDataPoint, ZoneData } from '../types';

interface DashboardProps {
  profile: UserProfile;
  thresholdData: ChartDataPoint[];
  vo2MaxData: ChartDataPoint[];
  paceZones: ZoneData[];
  hrZones: ZoneData[];
  monthlyVolume: ChartDataPoint[];
}

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8'];

const parseTime = (timeStr: string) => {
  const parts = timeStr.split(':').map(Number);
  if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2]; // HH:MM:SS
  if (parts.length === 2) return parts[0] * 60 + parts[1]; // MM:SS
  return 0;
};

const formatSecondsToTime = (seconds: number) => {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = Math.floor(seconds % 60);
  if (h > 0) {
    return `${h}:${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  }
  return `${m}:${s.toString().padStart(2, '0')}`;
};

const calculatePace = (timeStr: string, dist: number) => {
  const totalSeconds = parseTime(timeStr);
  const paceSeconds = totalSeconds / dist;
  const m = Math.floor(paceSeconds / 60);
  const s = Math.floor(paceSeconds % 60);
  return `${m}:${s.toString().padStart(2, '0')}/km`;
};

export const Dashboard: React.FC<DashboardProps> = ({
  profile,
  thresholdData,
  vo2MaxData,
  paceZones,
  hrZones,
  monthlyVolume
}) => {
  const mainGoal = profile.goals.find(g => g.priority === 'A') || profile.goals[0];

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Top Row: Goal vs Prediction */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Main Goal Card */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-coros-blue"></div>
          <h2 className="text-lg font-bold text-gray-800 mb-4">TARGET RACE</h2>
          {mainGoal ? (
            <div className="space-y-3">
              <div className="flex justify-between items-baseline">
                <span className="text-sm text-gray-500">Event</span>
                <span className="font-semibold text-lg">{mainGoal.name}</span>
              </div>
              <div className="flex justify-between items-baseline">
                <span className="text-sm text-gray-500">Date</span>
                <span className="font-medium">{mainGoal.date}</span>
              </div>
              <div className="grid grid-cols-3 gap-2 mt-4">
                <div className="bg-blue-50 p-2 rounded text-center">
                  <p className="text-xs text-gray-500">Dist</p>
                  <p className="font-bold text-blue-700">{mainGoal.distanceKm}km</p>
                </div>
                <div className="bg-blue-50 p-2 rounded text-center">
                  <p className="text-xs text-gray-500">Time</p>
                  <p className="font-bold text-blue-700">{mainGoal.targetTimeStr}</p>
                </div>
                <div className="bg-blue-50 p-2 rounded text-center">
                  <p className="text-xs text-gray-500">Pace</p>
                  <p className="font-bold text-blue-700">
                    {calculatePace(mainGoal.targetTimeStr, mainGoal.distanceKm)}
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <p className="text-gray-400 italic">No main goal set.</p>
          )}
        </div>

        {/* Prediction Card */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-coros-orange"></div>
          <h2 className="text-lg font-bold text-gray-800 mb-4">COROS PREDICTION</h2>
          {mainGoal ? (
             <div className="space-y-3">
             <div className="flex justify-between items-baseline">
               <span className="text-sm text-gray-500">Event Type</span>
               <span className="font-semibold text-lg">Marathon Potential</span>
             </div>
             <div className="flex justify-between items-baseline">
                <span className="text-sm text-gray-500">Condition</span>
                <span className="text-green-600 font-bold">Excellent</span>
             </div>
             <div className="grid grid-cols-2 gap-2 mt-4">
               <div className="bg-orange-50 p-2 rounded text-center">
                 <p className="text-xs text-gray-500">Predicted Time</p>
                 <p className="font-bold text-orange-700">{profile.corosPrediction.marathonTime}</p>
               </div>
               <div className="bg-orange-50 p-2 rounded text-center">
                 <p className="text-xs text-gray-500">Predicted Pace</p>
                 <p className="font-bold text-orange-700">
                   {calculatePace(profile.corosPrediction.marathonTime, 42.195)}
                 </p>
               </div>
             </div>
             {/* Simple Delta */}
             <div className="mt-2 text-center text-xs">
                Gap to Goal: <span className="font-mono text-red-500">+12:30</span> (Need work on Threshold)
             </div>
           </div>
          ) : (
            <p className="text-gray-400">Set a goal to see comparison.</p>
          )}
        </div>
      </div>

      {/* Middle Row: Trends */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        
        {/* Threshold Pace Chart */}
        <div className="bg-white p-4 rounded-xl shadow-sm">
            <h3 className="text-sm font-bold text-gray-700 mb-4">Threshold Pace (12 Weeks)</h3>
            <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={thresholdData}>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="date" tick={{fontSize: 10}} />
                        <YAxis 
                            domain={['auto', 'auto']} 
                            tick={{fontSize: 10}} 
                            label={{ value: 'Pace', angle: -90, position: 'insideLeft', fontSize: 10 }}
                            tickFormatter={(val) => formatSecondsToTime(val)}
                        />
                        <Tooltip 
                            formatter={(value: number) => [formatSecondsToTime(value), "Pace / km"]}
                            labelStyle={{color: '#374151'}}
                        />
                        <Legend wrapperStyle={{fontSize: '11px', marginTop: '5px'}} />
                        <Line type="monotone" dataKey="value" name="Threshold" stroke="#FF6B00" strokeWidth={2} dot={{r: 3}} activeDot={{r: 5}} />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </div>

        {/* VO2 Max Chart */}
        <div className="bg-white p-4 rounded-xl shadow-sm">
            <h3 className="text-sm font-bold text-gray-700 mb-4">VO2 Max (12 Weeks)</h3>
            <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={vo2MaxData}>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="date" tick={{fontSize: 10}} />
                        <YAxis domain={['auto', 'auto']} tick={{fontSize: 10}} />
                        <Tooltip labelStyle={{color: '#374151'}} />
                        <Legend wrapperStyle={{fontSize: '11px', marginTop: '5px'}} />
                        <Line type="monotone" dataKey="value" name="VO2 Max" stroke="#0057B8" strokeWidth={2} dot={{r: 3}} activeDot={{r: 5}} />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </div>

        {/* Monthly Volume Chart */}
        <div className="bg-white p-4 rounded-xl shadow-sm">
             <h3 className="text-sm font-bold text-gray-700 mb-4">Monthly Volume (Year)</h3>
             <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={monthlyVolume}>
                         <CartesianGrid strokeDasharray="3 3" vertical={false} />
                         <XAxis dataKey="date" tick={{fontSize: 10}} />
                         <YAxis tick={{fontSize: 10}} />
                         <Tooltip cursor={{fill: 'transparent'}} />
                         <Bar dataKey="value" name="Distance (km)" fill="#1A1A1A" radius={[4, 4, 0, 0]} />
                    </BarChart>
                </ResponsiveContainer>
             </div>
        </div>
      </div>

      {/* Bottom Row: Zones */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white p-4 rounded-xl shadow-sm">
             <h3 className="text-sm font-bold text-gray-700 mb-2">Pace Zones (Last 4 Weeks)</h3>
             <div className="h-48">
                <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                        <Pie data={paceZones} cx="50%" cy="50%" innerRadius={40} outerRadius={70} fill="#8884d8" paddingAngle={2} dataKey="value">
                             {paceZones.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.fill} />
                             ))}
                        </Pie>
                        <Tooltip />
                        <Legend iconSize={8} wrapperStyle={{fontSize: '10px'}} layout="vertical" align="right" verticalAlign="middle" />
                    </PieChart>
                </ResponsiveContainer>
             </div>
        </div>
        <div className="bg-white p-4 rounded-xl shadow-sm">
             <h3 className="text-sm font-bold text-gray-700 mb-2">Heart Rate Zones (Last 4 Weeks)</h3>
             <div className="h-48">
                <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                        <Pie data={hrZones} cx="50%" cy="50%" innerRadius={40} outerRadius={70} fill="#8884d8" paddingAngle={2} dataKey="value">
                             {hrZones.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.fill} />
                             ))}
                        </Pie>
                        <Tooltip />
                        <Legend iconSize={8} wrapperStyle={{fontSize: '10px'}} layout="vertical" align="right" verticalAlign="middle" />
                    </PieChart>
                </ResponsiveContainer>
             </div>
        </div>
      </div>
    </div>
  );
};