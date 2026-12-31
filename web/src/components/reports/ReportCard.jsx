import React from 'react';
import { 
  MapPin, 
  Calendar, 
  BrainCircuit, 
  Trash2, 
  Edit3, 
  ExternalLink,
  Clock,
  CheckCircle2,
  AlertTriangle
} from 'lucide-react';

export default function ReportCard({ report, onEdit, onDelete }) {
  const getStatusBadge = (status) => {
    switch (status?.toLowerCase()) {
      case 'pending':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'under review':
        return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'approved':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'assigned':
        return 'bg-indigo-50 text-indigo-700 border-indigo-200';
      case 'collected':
      case 'resolved':
        return 'bg-teal-50 text-teal-700 border-teal-200';
      case 'rejected':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      default:
        return 'bg-slate-100 text-slate-700 border-slate-200';
    }
  };

  const getPriorityBadge = (priority) => {
    switch (priority?.toLowerCase()) {
      case 'urgent':
        return 'bg-red-100 text-red-800 border-red-300';
      case 'high':
        return 'bg-orange-100 text-orange-800 border-orange-200';
      case 'low':
        return 'bg-slate-100 text-slate-600 border-slate-200';
      default:
        return 'bg-slate-100 text-slate-700 border-slate-200';
    }
  };

  const hasMedia = report.media && report.media.length > 0;
  const mediaUrl = hasMedia ? report.media[0].url : null;
  const isPending = report.status?.toLowerCase() === 'pending';

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm hover:shadow-md transition flex flex-col justify-between space-y-4 group">
      <div className="space-y-3">
        {/* Top Header: Code, Badges, Category */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
          <div className="flex items-center space-x-2">
            <span className="font-mono text-xs font-bold text-slate-800 bg-slate-100 px-2 py-0.5 rounded border border-slate-200">
              {report.report_code}
            </span>
            <span className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${getStatusBadge(report.status)}`}>
              {report.status}
            </span>
          </div>
          <span className={`text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded border ${getPriorityBadge(report.priority)}`}>
            {report.priority} Priority
          </span>
        </div>

        {/* Media Thumbnail & Title Content */}
        <div className="flex gap-4 items-start">
          {hasMedia && (
            <a
              href={mediaUrl}
              target="_blank"
              rel="noreferrer"
              className="relative w-20 h-20 rounded-lg overflow-hidden flex-shrink-0 border border-slate-200 group/img bg-slate-100"
              title="Click to view full image"
            >
              <img
                src={mediaUrl}
                alt={report.title}
                className="w-full h-full object-cover group-hover/img:scale-105 transition duration-300"
              />
              <div className="absolute inset-0 bg-black/30 opacity-0 group-hover/img:opacity-100 transition flex items-center justify-center text-white">
                <ExternalLink className="w-4 h-4" />
              </div>
            </a>
          )}

          <div className="space-y-1 flex-1 min-w-0">
            <div className="flex items-center space-x-2">
              <span className="text-xs font-semibold px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-200">
                {report.waste_category}
              </span>
            </div>
            <h3 className="text-sm font-bold text-slate-900 truncate" title={report.title}>
              {report.title}
            </h3>
            {report.description && (
              <p className="text-xs text-slate-500 line-clamp-2 leading-relaxed">
                {report.description}
              </p>
            )}
          </div>
        </div>

        {/* AI Classifier Result Box */}
        {report.ai_prediction && (
          <div className="bg-slate-50 border border-slate-200/80 rounded-lg p-2.5 flex items-start space-x-2.5">
            <div className="p-1 rounded bg-purple-100 text-purple-700 mt-0.5">
              <BrainCircuit className="w-3.5 h-3.5" />
            </div>
            <div className="text-[11px] leading-tight space-y-0.5 flex-1">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-slate-700">AI Inspection:</span>
                <span className="text-[10px] text-slate-400 font-mono">
                  {report.ai_prediction.model_name}
                </span>
              </div>
              {report.ai_prediction.prediction_status === 'completed' ? (
                <div className="text-slate-600">
                  Predicted: <span className="font-semibold text-purple-700">{report.ai_prediction.predicted_category}</span>{' '}
                  ({(report.ai_prediction.confidence * 100).toFixed(1)}% confidence)
                </div>
              ) : (
                <div className="text-slate-500 italic">
                  Model unavailable. Citizen selected category: <span className="font-medium text-slate-700">{report.waste_category}</span>.
                </div>
              )}
            </div>
          </div>
        )}

        {/* Location & Timestamp */}
        <div className="space-y-1 text-xs text-slate-500 pt-1">
          <div className="flex items-center space-x-1.5 truncate">
            <MapPin className="w-3.5 h-3.5 text-slate-400 flex-shrink-0" />
            <span className="truncate" title={report.address || `${report.latitude}, ${report.longitude}`}>
              {report.address || `${report.latitude}, ${report.longitude}`}
            </span>
          </div>
          <div className="flex items-center space-x-1.5 text-[11px] text-slate-400">
            <Calendar className="w-3.5 h-3.5 text-slate-400 flex-shrink-0" />
            <span>
              {report.created_at ? new Date(report.created_at).toLocaleString() : 'N/A'}
            </span>
          </div>
        </div>
      </div>

      {/* Footer Actions (Only for Pending reports) */}
      {isPending && (onEdit || onDelete) && (
        <div className="border-t border-slate-100 pt-3 flex items-center justify-end space-x-2">
          {onEdit && (
            <button
              onClick={() => onEdit(report)}
              className="inline-flex items-center space-x-1 text-xs px-2.5 py-1 text-slate-600 hover:text-emerald-700 hover:bg-slate-50 rounded border border-slate-200 transition"
            >
              <Edit3 className="w-3.5 h-3.5" />
              <span>Edit</span>
            </button>
          )}
          {onDelete && (
            <button
              onClick={() => onDelete(report.id)}
              className="inline-flex items-center space-x-1 text-xs px-2.5 py-1 text-red-600 hover:text-red-700 hover:bg-red-50 rounded border border-red-200 transition"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Cancel</span>
            </button>
          )}
        </div>
      )}
    </div>
  );
}

