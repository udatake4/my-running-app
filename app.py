
import React, { useState, useMemo } from 'react';
import { 
  LayoutDashboard, 
  Calendar, 
  Database, 
  UserCircle, 
  Trophy, 
  Activity, 
  TrendingUp,
  ChevronRight,
  Plus
} from 'lucide-react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  PieChart, Pie, Cell, BarChart, Bar, Legend 
} from 'recharts';
import { format, startOfMonth, endOfMonth, eachDayOfInterval, addMonths, isSameMonth } from 'date-fns';
import { ja } from 'date-fns/locale';

import { 
  DUMMY_WEEKLY_DATA, 
  DUMMY_PACE_ZONES, 
  DUMMY_HR_ZONES, 
  INITIAL_USER, 
  MONTHLY_MILEAGE 
} from './constants';
import { calculateTargetPace, getPeriodizationPhase, generateMenu } from './services/trainingService';
import { Goal, TrainingSession } from './types';

// Tab Components
const Dashboard: React.FC<{ user: any }> = ({ user }) => {
  const primaryGoal = user.goals[0];
  const targetPace = calculateTargetPace(primaryGoal.distance, primaryGoal.targetTime);
  const predictionPace = "4:10"; // Simulated data
  const predictionTime = "02:55:40"; // Simulated data

  return (
    <div className="space-y-6">
      {/* Goal & Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 col-span-1 md:col-span-2">
          <div className="flex items-center gap-3 mb-4">
            <Trophy className="text-amber-500" size={24} />
            <h2 className="text-xl font-bold">目標大会: {primaryGoal.name}</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-xs text-slate-500 uppercase font-semibold">日付</p>
              <p className="text-lg font-medium">{primaryGoal.date}</p>
            </div>
            <div>
              <p className="text-xs text-slate-500 uppercase font-semibold">距離</p>
              <p className="text-lg font-medium">{primaryGoal.distance}km</p>
            </div>
            <div>
              <p className="text-xs text-slate-500 uppercase font-semibold">目標タイム</p>
              <p className="text-lg font-bold text-blue-600">{primaryGoal.targetTime}</p>
            </div>
            <div>
              <p className="text-xs text-slate-500 uppercase font-semibold">目標ペース</p>
              <p className="text-lg font-medium">{targetPace} /km</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 flex flex-col justify-center">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-bold text-slate-500 uppercase">COROS 予測タイム</span>
            <Activity className="text-emerald-500" size={18} />
          </div>
          <div className="flex items-baseline gap-2">
            <h3 className="text-3xl font-black text-slate-800">{predictionTime}</h3>
            <span className="text-emerald-600 text-sm font-bold">▲ 4:19</span>
          </div>
          <p className="text-sm text-slate-500 mt-1">予測ペース: {predictionPace}/km</p>
        </div>
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
          <h3 className="text-sm font-bold text-slate-500 uppercase mb-4 flex items-center gap-2">
            <TrendingUp size={16} /> 閾値ペース (T-Pace) 推移 (12週間)
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={DUMMY_WEEKLY_DATA}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="week" fontSize={12} />
                <YAxis reversed domain={['auto', 'auto']} fontSize={12} />
                <Tooltip />
                <Line type="monotone" dataKey="thresholdPace" stroke="#3b82f6" strokeWidth={3} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
          <h3 className="text-sm font-bold text-slate-500 uppercase mb-4 flex items-center gap-2">
            <Activity size={16} /> VO2Max 推移
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={DUMMY_WEEKLY_DATA}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="week" fontSize={12} />
                <YAxis domain={['auto', 'auto']} fontSize={12} />
                <Tooltip />
                <Line type="monotone" dataKey="vo2max" stroke="#10b981" strokeWidth={3} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 col-span-1">
          <h3 className="text-sm font-bold text-slate-500 uppercase mb-4">ペースゾーン分布</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={DUMMY_PACE_ZONES} innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                  {DUMMY_PACE_ZONES.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend layout="vertical" verticalAlign="middle" align="right" />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 col-span-1">
          <h3 className="text-sm font-bold text-slate-500 uppercase mb-4">心拍数ゾーン分布</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={DUMMY_HR_ZONES} innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                  {DUMMY_HR_ZONES.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend layout="vertical" verticalAlign="middle" align="right" />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 col-span-1">
          <h3 className="text-sm font-bold text-slate-500 uppercase mb-4">月次走行距離 (km)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={MONTHLY_MILEAGE}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" fontSize={10} />
                <YAxis fontSize={12} />
                <Tooltip />
                <Bar dataKey="distance" fill="#6366f1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

const Schedule: React.FC<{ user: any }> = ({ user }) => {
  const primaryGoal = user.goals[0];
  const periodization = getPeriodizationPhase(primaryGoal.date);
  const [currentDate, setCurrentDate] = useState(new Date());

  const calendarDays = useMemo(() => {
    const start = startOfMonth(currentDate);
    const end = endOfMonth(addMonths(currentDate, 1));
    return eachDayOfInterval({ start, end });
  }, [currentDate]);

  const daysOfWeek = ['日', '月', '火', '水', '木', '金', '土'];

  return (
    <div className="space-y-6">
      {/* Periodization Header */}
      <div className="bg-blue-600 text-white p-6 rounded-2xl shadow-md">
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-2xl font-black">{periodization.phase}</h2>
          <span className="bg-blue-400/30 px-3 py-1 rounded-full text-xs font-bold">現在のフェーズ</span>
        </div>
        <p className="text-blue-100">{periodization.description}</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Calendar View */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold flex items-center gap-2">
              <Calendar size={20} className="text-slate-400" />
              トレーニングカレンダー
            </h3>
          </div>
          
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
             <div className="grid grid-cols-7 bg-slate-50 border-b border-slate-100">
               {daysOfWeek.map(d => (
                 <div key={d} className="p-2 text-center text-xs font-bold text-slate-400 uppercase">{d}</div>
               ))}
             </div>
             <div className="grid grid-cols-7">
               {calendarDays.map((date, i) => {
                 const menu = generateMenu(date, periodization.phase, user.vdot);
                 return (
                   <div key={i} className={`p-2 min-h-[100px] border-r border-b border-slate-100 flex flex-col ${!isSameMonth(date, currentDate) ? 'bg-slate-50/50 opacity-50' : ''}`}>
                     <span className="text-xs font-semibold text-slate-400 mb-1">{format(date, 'd')}</span>
                     <div className={`text-[10px] p-1 rounded font-bold mb-1 truncate ${
                       menu.type === 'Rest' ? 'bg-slate-100 text-slate-500' : 
                       menu.type === 'Interval' ? 'bg-red-100 text-red-600' :
                       menu.type === 'Threshold' ? 'bg-amber-100 text-amber-600' :
                       menu.type === 'Long' ? 'bg-blue-100 text-blue-600' : 'bg-emerald-100 text-emerald-600'
                     }`}>
                       {menu.title}
                     </div>
                     <p className="text-[9px] text-slate-500 leading-tight">{menu.description}</p>
                     {menu.pace && <p className="text-[9px] font-bold text-slate-700 mt-auto">@{menu.pace}</p>}
                   </div>
                 );
               })}
             </div>
          </div>
        </div>

        {/* Sidebar Info */}
        <div className="space-y-4">
           <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
             <h3 className="text-sm font-bold text-slate-500 uppercase mb-4">コーチのアドバイス</h3>
             <ul className="space-y-3">
               <li className="flex gap-2 text-sm">
                 <div className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-1.5 flex-shrink-0"></div>
                 <p className="text-slate-600">現在は基礎構築期です。心肺機能を高めるために、イージーペースでの走行距離を増やしましょう。</p>
               </li>
               <li className="flex gap-2 text-sm">
                 <div className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-1.5 flex-shrink-0"></div>
                 <p className="text-slate-600">週に一度のスピード練習（T-Pace）で毛細血管の発達を促します。</p>
               </li>
               <li className="flex gap-2 text-sm">
                 <div className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-1.5 flex-shrink-0"></div>
                 <p className="text-slate-600">睡眠時間をしっかり確保し、オーバートレーニングを防いでください。</p>
               </li>
             </ul>
           </div>

           <div className="bg-indigo-50 p-6 rounded-2xl border border-indigo-100">
              <h3 className="text-indigo-900 font-bold mb-2">メニューを編集</h3>
              <p className="text-xs text-indigo-700 mb-4">特定の日付の練習内容を変更したり、ランオフを設定できます。</p>
              <button className="w-full bg-indigo-600 text-white py-2 rounded-xl text-sm font-bold shadow-lg shadow-indigo-200 hover:bg-indigo-700 transition">
                カスタマイズを開始
              </button>
           </div>
        </div>
      </div>
    </div>
  );
};

const RunningData: React.FC = () => {
  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="bg-white p-8 rounded-3xl shadow-sm border border-slate-100 text-center">
        <div className="w-20 h-20 bg-blue-50 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-6">
          <Database size={32} />
        </div>
        <h2 className="text-2xl font-bold mb-2">ランニングデータの同期</h2>
        <p className="text-slate-500 mb-8">COROS、Garmin、Stravaなどのデータをアップロード、またはテキストで貼り付けて解析します。</p>

        <div className="space-y-4 text-left">
          <label className="block text-sm font-bold text-slate-700">COROS 生データのペースト</label>
          <textarea 
            className="w-full h-40 p-4 bg-slate-50 border border-slate-200 rounded-2xl focus:ring-2 focus:ring-blue-500 focus:outline-none text-sm font-mono"
            placeholder='{"activity": "running", "date": "2024-08-20", "duration": 3600, ...}'
          ></textarea>
          
          <div className="flex items-center gap-4">
            <div className="flex-1">
              <label className="block text-sm font-bold text-slate-700 mb-2">アクティビティ画像アップロード</label>
              <input type="file" className="block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 cursor-pointer" />
            </div>
            <button className="bg-blue-600 text-white px-6 py-2 rounded-full font-bold self-end hover:bg-blue-700 transition">
              解析実行
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

const Profile: React.FC<{ user: any; setUser: any }> = ({ user, setUser }) => {
  return (
    <div className="max-w-4xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6">
      <div className="bg-white p-6 rounded-3xl shadow-sm border border-slate-100 space-y-6">
        <div className="text-center">
          <div className="w-24 h-24 bg-slate-200 rounded-full mx-auto mb-4 overflow-hidden">
            <img src="https://picsum.photos/200" alt="avatar" className="w-full h-full object-cover" />
          </div>
          <h3 className="text-xl font-bold">{user.name}</h3>
          <p className="text-sm text-slate-500">VDOT: {user.vdot}</p>
        </div>
        
        <div className="pt-6 border-t border-slate-100 space-y-4">
          <div>
            <label className="text-xs font-bold text-slate-400 uppercase">最大心拍数</label>
            <p className="text-lg font-bold">{user.maxHR} bpm</p>
          </div>
          <div>
            <label className="text-xs font-bold text-slate-400 uppercase">PB (Full)</label>
            <p className="text-lg font-bold">3:10:45</p>
          </div>
        </div>
      </div>

      <div className="md:col-span-2 bg-white p-8 rounded-3xl shadow-sm border border-slate-100">
        <h2 className="text-xl font-bold mb-6">目標設定とプロフィール編集</h2>
        
        <form className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-1">
              <label className="text-sm font-bold text-slate-600">氏名</label>
              <input type="text" value={user.name} onChange={(e) => setUser({...user, name: e.target.value})} className="w-full p-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none" />
            </div>
            <div className="space-y-1">
              <label className="text-sm font-bold text-slate-600">生年月日</label>
              <input type="date" value={user.birthDate} className="w-full p-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:outline-none" />
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-md font-bold text-slate-800">登録済み大会</h3>
              <button type="button" className="text-blue-600 flex items-center gap-1 text-sm font-bold">
                <Plus size={16} /> 追加
              </button>
            </div>
            
            {user.goals.map((goal: Goal) => (
              <div key={goal.id} className="p-4 border border-slate-100 rounded-2xl bg-slate-50 space-y-3">
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="sm:col-span-2">
                    <label className="text-[10px] font-bold text-slate-400 uppercase">大会名</label>
                    <input type="text" value={goal.name} className="w-full p-2 bg-white border border-slate-200 rounded-lg text-sm" />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-slate-400 uppercase">日付</label>
                    <input type="date" value={goal.date} className="w-full p-2 bg-white border border-slate-200 rounded-lg text-sm" />
                  </div>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  <div>
                    <label className="text-[10px] font-bold text-slate-400 uppercase">距離 (km)</label>
                    <input type="number" value={goal.distance} className="w-full p-2 bg-white border border-slate-200 rounded-lg text-sm" />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-slate-400 uppercase">目標タイム</label>
                    <input type="text" value={goal.targetTime} className="w-full p-2 bg-white border border-slate-200 rounded-lg text-sm" />
                  </div>
                  <div>
                    <label className="text-[10px] font-bold text-slate-400 uppercase">優先度</label>
                    <select value={goal.priority} className="w-full p-2 bg-white border border-slate-200 rounded-lg text-sm">
                      <option value="A">本命 (A)</option>
                      <option value="B">調整 (B)</option>
                      <option value="C">練習 (C)</option>
                    </select>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <button type="submit" className="w-full bg-slate-900 text-white py-3 rounded-2xl font-bold hover:bg-slate-800 transition shadow-xl shadow-slate-200">
            変更を保存
          </button>
        </form>
      </div>
    </div>
  );
};

const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [user, setUser] = useState(INITIAL_USER);

  const tabs = [
    { id: 'dashboard', label: 'ダッシュボード', icon: LayoutDashboard },
    { id: 'schedule', label: '練習スケジュール', icon: Calendar },
    { id: 'data', label: 'ランニングデータ', icon: Database },
    { id: 'profile', label: 'プロフィール', icon: UserCircle },
  ];

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-slate-50">
      {/* Sidebar - Desktop */}
      <aside className="hidden md:flex flex-col w-64 bg-white border-r border-slate-100 p-6 sticky top-0 h-screen">
        <div className="flex items-center gap-3 mb-10">
          <div className="bg-blue-600 p-2 rounded-xl text-white shadow-lg shadow-blue-200">
            <Activity size={24} />
          </div>
          <h1 className="text-xl font-black tracking-tighter text-slate-800">V-DASH</h1>
        </div>

        <nav className="flex-1 space-y-2">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl font-bold transition-all ${
                activeTab === tab.id 
                ? 'bg-blue-50 text-blue-600 shadow-sm' 
                : 'text-slate-400 hover:text-slate-600 hover:bg-slate-50'
              }`}
            >
              <tab.icon size={20} />
              {tab.label}
              {activeTab === tab.id && <ChevronRight size={16} className="ml-auto" />}
            </button>
          ))}
        </nav>

        <div className="mt-auto p-4 bg-slate-900 rounded-2xl text-white">
          <p className="text-[10px] font-bold text-slate-400 uppercase mb-1">Coach Note</p>
          <p className="text-xs leading-relaxed italic">"一歩一歩の積み重ねが、ゴールへの最短距離です。"</p>
        </div>
      </aside>

      {/* Mobile Nav */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-slate-100 p-2 z-50 flex justify-around">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex flex-col items-center p-2 rounded-lg transition-all ${
              activeTab === tab.id ? 'text-blue-600' : 'text-slate-400'
            }`}
          >
            <tab.icon size={20} />
            <span className="text-[10px] font-bold mt-1">{tab.label}</span>
          </button>
        ))}
      </nav>

      {/* Main Content Area */}
      <main className="flex-1 p-4 md:p-8 lg:p-12 pb-24 md:pb-8 overflow-y-auto">
        <header className="flex items-center justify-between mb-8">
          <h2 className="text-2xl font-black text-slate-800">
            {tabs.find(t => t.id === activeTab)?.label}
          </h2>
          <div className="flex items-center gap-4">
            <div className="text-right hidden sm:block">
              <p className="text-xs font-bold text-slate-400 uppercase">今日のコンディション</p>
              <p className="text-sm font-bold text-emerald-500">良好 (Excellent)</p>
            </div>
            <div className="w-10 h-10 bg-slate-200 rounded-full overflow-hidden border-2 border-white shadow-sm">
               <img src="https://picsum.photos/100" alt="profile" />
            </div>
          </div>
        </header>

        {activeTab === 'dashboard' && <Dashboard user={user} />}
        {activeTab === 'schedule' && <Schedule user={user} />}
        {activeTab === 'data' && <RunningData />}
        {activeTab === 'profile' && <Profile user={user} setUser={setUser} />}
      </main>
    </div>
  );
};

export default App;
