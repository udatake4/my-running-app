import React, { useState, useEffect } from 'react';
import { UserProfile, Workout, WorkoutType } from '../types';
import { calculateTrainingPhase, formatDate } from '../utils';
import { ChevronLeft, ChevronRight, Edit2, Check, X, RefreshCw } from 'lucide-react';

interface ScheduleProps {
  profile: UserProfile;
}

// Allowed Workout Types
const WORKOUT_TYPES: WorkoutType[] = [
    'ロング',
    'VO2Max',
    'クルーズインターバル',
    '閾値走',
    'ペース走',
    'ファルトレク',
    'リカバリージョグ',
    '完全休養'
];

// Helper to get detailed COROS-ready description based on type
const getDefaultDescription = (type: WorkoutType): string => {
    switch (type) {
        case 'ロング': 
            return '【設定: ロング走】\n1. ウォームアップ: なし (最初からメイン)\n2. ラン: 設定時間/距離 @ Zone2 (会話ができるペース)\n3. クールダウン: なし\n\n※アドバイス: 一定ペースを維持し、脚作りと脂肪燃焼効率を高める。ラスト10分〜15分のみMペース(レースペース)まで上げても良い。給水を確実に。';
        case 'VO2Max': 
            return '【設定: インターバル】\n1. ウォームアップ: 15分 (ジョグ + 流し3本)\n2. インターバル: 5セット\n   - 疾走: 3分 (または1000m) @ Zone5 (Iペース/きつい)\n   - レスト: 2分 (ゆっくりジョグ)\n3. クールダウン: 15分 (ジョグ)\n\n※アドバイス: 疾走区間はフォームを大きく保つ。最大酸素摂取量を刺激する強度で。';
        case 'クルーズインターバル': 
            return '【設定: 閾値インターバル】\n1. ウォームアップ: 15分 (ジョグ)\n2. インターバル: 4〜6セット\n   - 疾走: 1.6km (または8分) @ Zone4 (Tペース/快適にきつい)\n   - レスト: 1分 (停止または歩き)\n3. クールダウン: 10分 (ジョグ)\n\n※アドバイス: 乳酸除去能力を高める。レストを短く保つのが鍵。ペースを落とさない。';
        case '閾値走': 
            return '【設定: テンポ走】\n1. ウォームアップ: 20分 (ジョグ)\n2. ラン: 20分 @ Zone4 (Tペース/快適にきつい)\n3. クールダウン: 20分 (ジョグ)\n\n※アドバイス: 「快適にきつい」感覚を20分間我慢して維持する練習。';
        case 'ペース走': 
            return '【設定: ペース走】\n1. ウォームアップ: 2km (ジョグ)\n2. ラン: 設定距離 @ Zone3 (Mペース/マラソン目標ペース)\n3. クールダウン: 2km (ジョグ)\n\n※アドバイス: 本番のレースペース感覚を身体に染み込ませる。一定のリズムを刻む。';
        case 'ファルトレク': 
            return '【設定: ファルトレク】\n1. ウォームアップ: 10分 (ジョグ)\n2. ラン: 30〜40分 (自由走)\n   - 地形の変化や電柱を目安に、ダッシュ(1-3分)とジョグをランダムに繰り返す\n3. クールダウン: 10分 (ジョグ)\n\n※アドバイス: 時計を見ずに身体の感覚でスピード変化を楽しむ。心肺機能への刺激を入れる。';
        case 'リカバリージョグ': 
            return '【設定: ジョグ】\n1. ラン: 設定時間 @ Zone1-2 (非常にゆっくり)\n\n※アドバイス: 疲労を抜くことが目的。速く走ってはいけない。フォームや接地を意識してリラックスする。';
        case '完全休養': 
            return '【設定: 休養】\n・ランニングアクティビティなし\n\n※アドバイス: ストレッチ、入浴、十分な睡眠で回復に努める。';
        default: 
            return '詳細設定を入力してください。';
    }
};

// Generate workouts logic
const generateWorkoutsForMonth = (year: number, month: number, phase: string): Workout[] => {
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const workouts: Workout[] = [];

  for (let i = 1; i <= daysInMonth; i++) {
    const date = new Date(year, month, i);
    const dayOfWeek = date.getDay(); // 0 = Sun
    const dateStr = date.toISOString().split('T')[0];

    let type: WorkoutType = 'リカバリージョグ';
    let dist = 6;
    let time = 40;
    
    // Default Pattern
    if (dayOfWeek === 1) { // Mon
        type = '完全休養';
        dist = 0;
        time = 0;
    } else if (dayOfWeek === 2) { // Tue
        type = 'VO2Max';
        dist = 10;
        time = 60;
    } else if (dayOfWeek === 3) { // Wed
        type = 'リカバリージョグ';
        dist = 8;
        time = 50;
    } else if (dayOfWeek === 4) { // Thu
        type = '閾値走';
        dist = 12;
        time = 70;
    } else if (dayOfWeek === 5) { // Fri
        type = 'リカバリージョグ';
        dist = 6;
        time = 40;
    } else if (dayOfWeek === 6) { // Sat
        type = 'ペース走';
        dist = 15;
        time = 90;
    } else if (dayOfWeek === 0) { // Sun
        type = 'ロング';
        dist = 20;
        time = 120;
    }

    // Taper adjustments
    if ((phase.includes("Taper") || phase.includes("調整")) && type !== '完全休養') {
        dist = Math.floor(dist * 0.6);
        time = Math.floor(time * 0.6);
    }

    workouts.push({
        id: `w-${dateStr}`,
        date: dateStr,
        title: type, // Initial title matches type
        type: type,
        distance: dist,
        timeMinutes: time,
        description: getDefaultDescription(type),
        completed: false
    });
  }
  return workouts;
};

const Schedule: React.FC<ScheduleProps> = ({ profile }) => {
  const [currentDate, setCurrentDate] = useState(new Date());
  const [workouts, setWorkouts] = useState<Workout[]>([]);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editForm, setEditForm] = useState<Partial<Workout>>({});

  const targetRace = profile.goals[0];
  
  // Calculate phase based on the CURRENTLY DISPLAYED month, not today.
  // Using the 15th of the month to safely determine the phase for that month.
  const phase = targetRace 
    ? calculateTrainingPhase(new Date(currentDate.getFullYear(), currentDate.getMonth(), 15), targetRace.date) 
    : "基礎構築期";

  useEffect(() => {
    const w = generateWorkoutsForMonth(currentDate.getFullYear(), currentDate.getMonth(), phase);
    setWorkouts(w);
  }, [currentDate.getFullYear(), currentDate.getMonth(), phase]); // Regenerate when date or phase changes

  const handlePrevMonth = () => {
    setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() - 1, 1));
  };

  const handleNextMonth = () => {
    setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() + 1, 1));
  };

  const startEdit = (workout: Workout) => {
    setEditingId(workout.id);
    setEditForm(workout);
  };

  const saveEdit = () => {
    setWorkouts(prev => prev.map(w => w.id === editingId ? { ...w, ...editForm } as Workout : w));
    setEditingId(null);
  };

  const cancelEdit = () => {
    setEditingId(null);
    setEditForm({});
  };

  const handleTypeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
      const newType = e.target.value as WorkoutType;
      // When type changes, we update the description to the default for that type
      setEditForm({
          ...editForm,
          type: newType,
          title: newType, // Update title to match type for clarity
          description: getDefaultDescription(newType)
      });
  };

  const makeRestDay = (id: string) => {
    setWorkouts(prev => prev.map(w => w.id === id ? { 
        ...w, 
        type: '完全休養', 
        title: '完全休養', 
        distance: 0, 
        timeMinutes: 0,
        description: getDefaultDescription('完全休養') 
    } : w));
    setEditingId(null);
  };

  const getTypeColor = (type: WorkoutType) => {
    switch (type) {
        case 'VO2Max':
        case 'クルーズインターバル': return 'bg-red-100 text-red-700 border-red-200';
        case '閾値走': return 'bg-amber-100 text-amber-700 border-amber-200';
        case 'ロング': 
        case 'ペース走': return 'bg-indigo-100 text-indigo-700 border-indigo-200';
        case 'ファルトレク': return 'bg-purple-100 text-purple-700 border-purple-200';
        case '完全休養': return 'bg-slate-100 text-slate-500 border-slate-200';
        default: return 'bg-green-100 text-green-700 border-green-200'; // Easy/Recovery
    }
  };

  return (
    <div className="space-y-6">
      {/* Header & Phase */}
      <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-100 flex flex-col md:flex-row items-center justify-between">
        <div>
            <h2 className="text-xl font-bold text-slate-800">練習スケジュール</h2>
            <div className="flex items-center mt-1">
                <span className="text-sm text-slate-500 mr-2">現在の期分け:</span>
                <span className="px-3 py-1 bg-indigo-50 text-indigo-700 text-xs font-semibold rounded-full border border-indigo-100">
                    {phase}
                </span>
            </div>
        </div>
        <div className="flex items-center space-x-4 mt-4 md:mt-0">
            <button onClick={handlePrevMonth} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                <ChevronLeft className="w-5 h-5 text-slate-600"/>
            </button>
            <h3 className="text-lg font-semibold w-32 text-center">
                {currentDate.toLocaleDateString('ja-JP', { month: 'long', year: 'numeric' })}
            </h3>
            <button onClick={handleNextMonth} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                <ChevronRight className="w-5 h-5 text-slate-600"/>
            </button>
        </div>
      </div>

      {/* List View */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-100 overflow-hidden">
        <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
                <thead className="bg-slate-50">
                    <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider w-24">日付</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider w-40">タイプ</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider w-24">時間 (分)</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider w-24">距離 (km)</th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">詳細設定 (COROS用)</th>
                        <th className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase tracking-wider w-24">操作</th>
                    </tr>
                </thead>
                <tbody className="bg-white divide-y divide-slate-200">
                    {workouts.map((workout) => (
                        <tr key={workout.id} className="hover:bg-slate-50 transition-colors">
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600 font-medium align-top">
                                {formatDate(workout.date)}
                            </td>
                            
                            {/* Type Selection */}
                            <td className="px-6 py-4 whitespace-nowrap align-top">
                                {editingId === workout.id ? (
                                    <select 
                                        className="border rounded p-1 w-full text-xs bg-white"
                                        value={editForm.type}
                                        onChange={handleTypeChange}
                                    >
                                        {WORKOUT_TYPES.map(t => (
                                            <option key={t} value={t}>{t}</option>
                                        ))}
                                    </select>
                                ) : (
                                    <span className={`px-2 py-1 text-xs font-medium rounded-md border ${getTypeColor(workout.type)}`}>
                                        {workout.type}
                                    </span>
                                )}
                            </td>

                            {/* Time Input */}
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600 align-top">
                                {editingId === workout.id ? (
                                    <div className="flex items-center">
                                        <input 
                                            type="number" 
                                            className="border rounded p-1 w-16 text-xs text-right" 
                                            value={editForm.timeMinutes} 
                                            onChange={(e) => setEditForm({...editForm, timeMinutes: Number(e.target.value)})}
                                        />
                                        <span className="ml-1 text-xs text-slate-400">分</span>
                                    </div>
                                ) : (
                                    <span>{workout.timeMinutes > 0 ? `${workout.timeMinutes}分` : '-'}</span>
                                )}
                            </td>

                            {/* Distance Input */}
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600 align-top">
                                 {editingId === workout.id ? (
                                    <div className="flex items-center">
                                        <input 
                                            type="number" 
                                            className="border rounded p-1 w-16 text-xs text-right" 
                                            value={editForm.distance} 
                                            onChange={(e) => setEditForm({...editForm, distance: Number(e.target.value)})}
                                        />
                                        <span className="ml-1 text-xs text-slate-400">km</span>
                                    </div>
                                ) : (
                                    <span>{workout.distance} km</span>
                                )}
                            </td>

                            {/* Description */}
                            <td className="px-6 py-4 text-xs text-slate-500 whitespace-pre-wrap align-top font-mono">
                                {editingId === workout.id ? (
                                    <textarea 
                                        className="border rounded p-2 w-full text-xs h-32 font-mono"
                                        value={editForm.description}
                                        onChange={(e) => setEditForm({...editForm, description: e.target.value})}
                                    />
                                ) : (
                                    workout.description
                                )}
                            </td>

                            {/* Actions */}
                            <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium align-top">
                                {editingId === workout.id ? (
                                    <div className="flex flex-col space-y-2 items-end">
                                        <button onClick={saveEdit} className="text-green-600 hover:text-green-800 flex items-center"><Check size={16} className="mr-1"/> 保存</button>
                                        <button onClick={() => makeRestDay(workout.id)} className="text-indigo-600 hover:text-indigo-800 flex items-center"><RefreshCw size={16} className="mr-1"/> 休養</button>
                                        <button onClick={cancelEdit} className="text-red-500 hover:text-red-700 flex items-center"><X size={16} className="mr-1"/> ｷｬﾝｾﾙ</button>
                                    </div>
                                ) : (
                                    <button onClick={() => startEdit(workout)} className="text-slate-400 hover:text-indigo-600">
                                        <Edit2 size={16} />
                                    </button>
                                )}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
      </div>
    </div>
  );
};

export default Schedule;