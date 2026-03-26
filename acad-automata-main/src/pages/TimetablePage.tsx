import React from 'react';
import { AppSidebar } from '@/components/AppSidebar';
import { TimetableGrid } from '@/components/TimetableGrid';
import { useTimetableStore } from '@/store/timetableStore';
import { toast } from "sonner";
import { Loader2, RefreshCw, Layers } from 'lucide-react';

export default function TimetablePage() {
  const { 
    classes, 
    selectedClass, 
    setSelectedClass, 
    isGenerated, 
    fetchInitialData 
  } = useTimetableStore();

  const [isRegenerating, setIsRegenerating] = React.useState(false);

  // 1. Global Generation Logic
  const handleRegenerate = async () => {
    setIsRegenerating(true);
    try {
      const response = await fetch('http://localhost:5000/api/generate', { 
        method: 'POST' 
      });
      const data = await response.json();
      
      if (data.success) {
        // IMPORTANT: Refresh the frontend store with the new global data
        await fetchInitialData();
        toast.success("All 16 sections generated without conflicts!");
      } else {
        toast.error("Generation failed: " + data.error);
      }
    } catch (error) {
      toast.error("Backend connection error.");
    } finally {
      setIsRegenerating(false);
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      <AppSidebar />
      
      <main className="flex-1 ml-64 p-8">
        <div className="max-w-7xl mx-auto space-y-6">
          
          {/* PRODUCTION HEADER: Section Switcher */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-5 rounded-2xl shadow-sm border border-slate-200 print:hidden">
            <div className="flex items-center gap-4">
              <div className="bg-emerald-100 p-2 rounded-lg text-emerald-600">
                <Layers size={20} />
              </div>
              <div>
                <label className="block text-[10px] font-bold text-slate-400 uppercase tracking-widest">
                  Current View
                </label>
                <select 
                  value={selectedClass || ''} 
                  onChange={(e) => setSelectedClass(e.target.value)}
                  className="bg-transparent font-bold text-slate-900 outline-none cursor-pointer focus:text-emerald-600 transition-colors"
                >
                  <option value="" disabled>Select a Section</option>
                  {classes.map((c) => (
                    <option key={c.id} value={c.id}>
                      Semester {c.semester} — Section {c.sectionName}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button
                onClick={handleRegenerate}
                disabled={isRegenerating}
                className="flex items-center gap-2 px-5 py-2.5 bg-slate-900 text-white rounded-xl font-semibold text-sm hover:bg-slate-800 transition-all disabled:opacity-50"
              >
                {isRegenerating ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <RefreshCw className="h-4 w-4" />
                )}
                Regenerate All Sections
              </button>
            </div>
          </div>

          {/* THE GRID: Displays based on selectedClass */}
          <div className="relative">
            {!selectedClass && isGenerated && (
              <div className="absolute inset-0 z-10 flex items-center justify-center bg-slate-50/80 backdrop-blur-[2px] rounded-xl">
                <p className="bg-white px-6 py-3 rounded-full shadow-lg font-bold text-slate-600 border border-slate-200">
                  Please select a Section to view its timetable
                </p>
              </div>
            )}
            <TimetableGrid />
          </div>
          
          {/* QUICK STATS FOR COORDINATOR */}
          {isGenerated && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 print:hidden">
              <div className="bg-emerald-50/50 border border-emerald-100 p-4 rounded-xl">
                <p className="text-xs font-bold text-emerald-600 uppercase">Status</p>
                <p className="text-sm font-medium text-emerald-800">No Teacher Overlaps Detected</p>
              </div>
              <div className="bg-blue-50/50 border border-blue-100 p-4 rounded-xl">
                <p className="text-xs font-bold text-blue-600 uppercase">Configuration</p>
                <p className="text-sm font-medium text-blue-800">8 Semesters | 16 Sections</p>
              </div>
              <div className="bg-slate-100/50 border border-slate-200 p-4 rounded-xl">
                <p className="text-xs font-bold text-slate-500 uppercase">Institutional Rule</p>
                <p className="text-sm font-medium text-slate-700">Monday: Strict Theory Only</p>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}