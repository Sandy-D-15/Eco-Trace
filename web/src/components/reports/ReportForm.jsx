import React, { useEffect, useState } from 'react';
import { Send, AlertCircle, CheckCircle2, RefreshCw, Leaf } from 'lucide-react';
import ImageUploader from './ImageUploader';
import LocationPicker from './LocationPicker';
import reportService from '../../services/reportService';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Select } from '../ui/Select';
import { useToast } from '../ui/Toast';

export default function ReportForm({ onSuccess, onViewReports, initialData = null }) {
  const [categories, setCategories] = useState([]);
  const [categoriesLoading, setCategoriesLoading] = useState(true);
  const [categoriesError, setCategoriesError] = useState(null);

  const [title, setTitle] = useState(initialData?.title || '');
  const [wasteCategory, setWasteCategory] = useState(initialData?.waste_category || '');
  const [priority, setPriority] = useState(initialData?.priority || 'medium');
  const [description, setDescription] = useState(initialData?.description || '');
  const [latitude, setLatitude] = useState(initialData?.latitude ?? 19.1136);
  const [longitude, setLongitude] = useState(initialData?.longitude ?? 72.8697);
  const [address, setAddress] = useState(initialData?.address || 'Near Andheri West, SV Road, Mumbai');
  const [imageFile, setImageFile] = useState(null);

  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);
  const [successReport, setSuccessReport] = useState(null);
  const [manualCategory, setManualCategory] = useState('');
  const [manualCategoryConfirmed, setManualCategoryConfirmed] = useState(false);
  const [manualCategorySaving, setManualCategorySaving] = useState(false);
  const [manualCategoryError, setManualCategoryError] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});
  const { toast } = useToast();

  const loadCategories = async () => {
    setCategoriesLoading(true);
    setCategoriesError(null);
    try {
      const cats = await reportService.getCategories();
      if (!Array.isArray(cats) || cats.length === 0) {
        throw new Error('The backend returned no waste categories.');
      }
      setCategories(cats);
      setWasteCategory((current) => current || cats[0]);
    } catch (err) {
      setCategories([]);
      setCategoriesError(
        err.response?.data?.message || err.message || 'Failed to load waste categories.'
      );
      toast({ type: 'danger', title: 'Categories unavailable', message: 'Retry to load waste categories.' });
    } finally {
      setCategoriesLoading(false);
    }
  };

  useEffect(() => {
    loadCategories();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMessage(null);
    setSuccessReport(null);
    setManualCategoryConfirmed(false);
    setManualCategoryError('');
    const nextErrors = {};

    if (!title.trim()) {
      nextErrors.title = 'Please provide a title for the waste report.';
    }

    if (!wasteCategory) {
      nextErrors.wasteCategory = 'Please select a waste category.';
    }

    if (latitude === null || longitude === null || isNaN(latitude) || isNaN(longitude)) {
      nextErrors.location = 'Valid GPS coordinates are required.';
    }

    setFieldErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) {
      setErrorMessage('Please correct the highlighted fields.');
      return;
    }

    setSubmitting(true);

    try {
      const formData = new FormData();
      formData.append('title', title.trim());
      formData.append('waste_category', wasteCategory);
      formData.append('priority', priority);
      formData.append('description', description.trim());
      formData.append('latitude', latitude);
      formData.append('longitude', longitude);
      if (address) formData.append('address', address.trim());
      if (imageFile) formData.append('image', imageFile);

      const response = await reportService.submitReport(formData);
      setSuccessReport(response.data);
      setManualCategory(response.data.waste_category || wasteCategory);
      if (response.data.ai_prediction?.manual_category_required) {
        toast({ type: 'info', title: 'Manual category required', message: response.data.report_code });
      } else {
        toast({ type: 'success', title: 'Report submitted', message: response.data.report_code });
      }

      // Reset form
      setTitle('');
      setDescription('');
      setImageFile(null);

      if (onSuccess) {
        onSuccess(response.data);
      }
    } catch (err) {
      const msg = err.response?.data?.message || err.message || 'Failed to submit report. Please check connection.';
      setErrorMessage(msg);
      toast({ type: 'danger', title: 'Report not submitted', message: msg });
    } finally {
      setSubmitting(false);
    }
  };

  const confirmManualCategory = async () => {
    if (!successReport?.id || !manualCategory) return;
    setManualCategorySaving(true);
    setManualCategoryError('');
    try {
      let updatedReport = successReport;
      if (manualCategory !== successReport.waste_category) {
        updatedReport = await reportService.updateReport(successReport.id, {
          waste_category: manualCategory,
        });
      }
      setSuccessReport({
        ...updatedReport,
        ai_prediction: {
          ...successReport.ai_prediction,
          manual_category_required: false,
          manual_selection_confirmed: true,
        },
      });
      setManualCategoryConfirmed(true);
      toast({ type: 'success', title: 'Manual category confirmed', message: manualCategory });
    } catch (requestError) {
      const message = requestError.response?.data?.message || requestError.message || 'The manual category could not be saved.';
      setManualCategoryError(message);
      toast({ type: 'danger', title: 'Category update failed', message });
    } finally {
      setManualCategorySaving(false);
    }
  };

  return (
    <div className="glass-card rounded-xl p-5 sm:p-8">
      {successReport ? (
        <div className="py-6 text-center space-y-4">
          <div className="w-16 h-16 bg-emerald-100 text-emerald-700 rounded-full flex items-center justify-center mx-auto shadow-sm">
            <CheckCircle2 className="w-9 h-9" />
          </div>
          <div className="space-y-1">
            <h3 className="text-xl font-bold text-slate-900">Waste Report Submitted!</h3>
            <p className="text-sm text-slate-500">
              Report Tracking ID:{' '}
              <span className="font-mono font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                {successReport.report_code}
              </span>
            </p>
          </div>

          {successReport.duplicate_detection?.status === 'unavailable' && (
            <div className="mx-auto max-w-md rounded-xl border border-amber-200 bg-amber-50 p-3.5 text-left text-xs text-amber-900">
              <p className="font-semibold">Duplicate check unavailable</p>
              <p className="mt-1">
                Your report was saved successfully. Automatic duplicate review could not be completed.
              </p>
            </div>
          )}

          {successReport.duplicate_detection?.status === 'completed' &&
            successReport.duplicate_summary?.matches_count > 0 && (
              <div className="mx-auto max-w-md rounded-xl border border-amber-200 bg-amber-50 p-3.5 text-left text-xs text-amber-900">
                <p className="font-semibold">
                  {successReport.duplicate_summary.duplicate_status === 'high_likelihood'
                    ? 'A high-likelihood match was flagged for review'
                    : 'A possible match was flagged for review'}
                </p>
                <p className="mt-1">
                  {successReport.duplicate_summary.matches_count} related report
                  {successReport.duplicate_summary.matches_count === 1 ? '' : 's'} found.
                  The report remains submitted and will not be removed automatically.
                </p>
                <p className="mt-1 text-amber-800">
                  Highest similarity score: {Number(successReport.duplicate_summary.highest_score).toFixed(1)}/100
                  {' '}(not a probability).
                </p>
              </div>
            )}

          {successReport.duplicate_detection?.status === 'completed' &&
            successReport.duplicate_summary?.matches_count === 0 && (
              <div className="mx-auto max-w-md rounded-xl border border-emerald-200 bg-emerald-50 p-3.5 text-left text-xs text-emerald-900">
                No potential duplicates were found among recent active reports.
              </div>
            )}

          {successReport.ai_prediction && (
            <div className="max-w-md mx-auto p-3.5 bg-slate-50 border border-slate-200 rounded-xl text-left text-xs text-slate-600 space-y-1">
              <span className="font-semibold text-slate-800">AI Inspection Status:</span>
              <p>
                Status: <span className="font-medium capitalize">{successReport.ai_prediction.prediction_status.replace('_', ' ')}</span>
              </p>
              {successReport.ai_prediction.predicted_category && (
                <p>
                  Predicted Category: <span className="font-bold text-purple-700">{successReport.ai_prediction.predicted_category}</span>{' '}
                  ({(successReport.ai_prediction.confidence * 100).toFixed(1)}% confidence)
                </p>
              )}
              {successReport.ai_prediction.manual_category_required && (
                <div role="status" className="mt-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-amber-900">
                  <p className="font-semibold">
                    {manualCategoryConfirmed ? 'Manual category confirmed' : 'Low confidence: choose the category manually'}
                  </p>
                  <p className="mt-1">
                    The classifier's top candidate was {successReport.ai_prediction.candidate_category || 'uncertain'}.
                    {manualCategoryConfirmed
                      ? <> The report category is <strong>{successReport.waste_category}</strong>.</>
                      : ' Review or change the category below to continue.'}
                  </p>
                  <p className="mt-1">
                    This baseline predicts only Paper, Glass, Metal, Plastic, and Other. Organic, E-Waste,
                    Construction Waste, and Mixed Waste are not predicted; select those manually when appropriate.
                  </p>
                  {!manualCategoryConfirmed && (
                    <div className="mt-3 space-y-2">
                      <Select
                        label="Confirm report category"
                        value={manualCategory}
                        onChange={(event) => setManualCategory(event.target.value)}
                        disabled={manualCategorySaving || categories.length === 0}
                      >
                        {categories.map((category) => <option key={category} value={category}>{category}</option>)}
                      </Select>
                      {manualCategoryError && <p role="alert" className="text-rose-700">{manualCategoryError}</p>}
                      <Button type="button" onClick={confirmManualCategory} loading={manualCategorySaving}>
                        Confirm category
                      </Button>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

          <div className="flex flex-wrap justify-center gap-2 pt-2">
            <button
              type="button"
              onClick={() => setSuccessReport(null)}
              className="px-5 py-2 text-xs font-semibold rounded-lg bg-primary-600 text-white hover:bg-primary-700 transition shadow"
            >
              Submit Another Report
            </button>
            {onViewReports && (
              <button
                type="button"
                onClick={onViewReports}
                className="rounded-lg border border-slate-300 bg-slate-50 px-5 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-100"
              >
                View My Reports
              </button>
            )}
          </div>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="border-b border-neutral-200 pb-5 dark:border-neutral-800">
            <div className="flex items-center space-x-2">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-primary-100 to-accent-100 text-primary-700 dark:from-primary-500/20 dark:to-accent-500/20 dark:text-accent-300">
                <Leaf className="h-5 w-5" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-neutral-900 dark:text-neutral-100">Report waste accumulation</h2>
                <p className="text-xs text-neutral-500 dark:text-neutral-400">
                  Upload photos, select a category, and share the location for municipal review.
                </p>
              </div>
            </div>
          </div>

          {errorMessage && (
            <div className="p-3.5 bg-red-50 border border-red-200 rounded-xl flex items-start space-x-2.5 text-xs text-red-800">
              <AlertCircle className="w-4 h-4 flex-shrink-0 text-red-600 mt-0.5" />
              <span>{errorMessage}</span>
            </div>
          )}

          {categoriesError && (
            <div role="alert" className="p-3.5 bg-red-50 border border-red-200 rounded-xl flex items-center justify-between gap-3 text-xs text-red-800">
              <span>{categoriesError}</span>
              <button
                type="button"
                onClick={loadCategories}
                className="font-semibold underline"
              >
                Retry
              </button>
            </div>
          )}

          {/* Title */}
          <Input
            label="Report title *"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. Garbage pile overflowing on roadside near metro pillar"
            maxLength={150}
            required
            error={fieldErrors.title}
          />

          {/* Category & Priority Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <Select
                label="Waste category *"
                value={wasteCategory}
                onChange={(e) => setWasteCategory(e.target.value)}
                disabled={categoriesLoading || categories.length === 0}
                error={fieldErrors.wasteCategory}
              >
                {categoriesLoading && <option value="">Loading categories...</option>}
                {!categoriesLoading && categories.length === 0 && <option value="">Categories unavailable</option>}
                {categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </Select>
              <p className="mt-1 text-[11px] text-slate-500">
                Choose the category manually. The image model covers five classes only and will not replace your selection.
              </p>
            </div>

            <div>
              <Select
                label="Priority level"
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
              >
                <option value="low">Low (Minor accumulation)</option>
                <option value="medium">Medium (Standard bins full)</option>
                <option value="high">High (Blocking sidewalk/traffic)</option>
                <option value="urgent">Urgent (Hazardous / bio-waste)</option>
              </Select>
            </div>
          </div>

          {/* Description */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 tracking-wide uppercase mb-1">
              Detailed Description <span className="text-slate-400 font-normal">(Optional)</span>
            </label>
            <textarea
              aria-label="Waste report description"
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Provide any specific details: landmark, smell, approximate volume, etc."
              className="w-full text-sm px-3.5 py-2.5 border border-slate-300 rounded-xl focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-600 outline-none bg-white transition"
            />
          </div>

          {/* Image Uploader */}
          <ImageUploader file={imageFile} onFileChange={setImageFile} />

          {/* Location Picker */}
          <LocationPicker
            latitude={latitude}
            longitude={longitude}
            address={address}
            onLocationChange={(loc) => {
              setLatitude(loc.latitude);
              setLongitude(loc.longitude);
              if (loc.address !== undefined) setAddress(loc.address);
            }}
          />

          {/* Submit Button */}
          <div className="pt-2">
            <Button
              type="submit"
              loading={submitting}
              disabled={categoriesLoading || categories.length === 0}
              className="w-full"
            >
              {submitting ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin text-emerald-300" />
                  <span>Submitting & Analyzing with AI...</span>
                </>
              ) : (
                <>
                  <Send className="w-4 h-4" />
                  <span>Submit Waste Report</span>
                </>
              )}
            </Button>
          </div>
        </form>
      )}
    </div>
  );
}
