import React, { useEffect, useMemo, useRef, useState } from 'react';
import { UploadCloud, Image as ImageIcon, X, AlertCircle } from 'lucide-react';

export default function ImageUploader({ file, onFileChange }) {
  const fileInputRef = useRef(null);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState(null);
  const previewUrl = useMemo(() => (file ? URL.createObjectURL(file) : null), [file]);

  useEffect(() => () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
  }, [previewUrl]);

  const validateAndSet = (selectedFile) => {
    setError(null);
    if (!selectedFile) return;

    // Check type
    const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
    if (!validTypes.includes(selectedFile.type)) {
      setError('Please upload a valid image (JPG, PNG, or WEBP).');
      return;
    }

    // Check size: 5 MB limit
    if (selectedFile.size > 5 * 1024 * 1024) {
      setError(`File size exceeds 5 MB (${(selectedFile.size / (1024 * 1024)).toFixed(1)} MB).`);
      return;
    }

    onFileChange(selectedFile);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSet(e.dataTransfer.files[0]);
    }
  };

  const handleRemove = (e) => {
    e.stopPropagation();
    onFileChange(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  return (
    <div className="space-y-2">
      <label className="block text-xs font-semibold text-slate-700 tracking-wide uppercase">
        Waste Photograph <span className="text-slate-400 font-normal">(Optional but recommended)</span>
      </label>

      {file ? (
        <div className="relative border border-slate-200 rounded-xl overflow-hidden bg-slate-900 shadow-sm max-w-md group">
          <img
            src={previewUrl}
            alt="Upload preview"
            className="w-full h-56 object-cover object-center"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/20 to-transparent flex items-end justify-between p-3">
            <div className="text-white text-xs truncate max-w-[75%]">
              <p className="font-medium truncate">{file.name}</p>
              <p className="text-slate-300 text-[11px]">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
            </div>
            <button
              type="button"
              onClick={handleRemove}
              aria-label="Remove uploaded image"
              className="p-1.5 bg-red-600/90 hover:bg-red-600 text-white rounded-lg shadow-md transition"
              title="Remove image"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      ) : (
        <div
          onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
          onDragLeave={() => setDragActive(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition ${
            dragActive
              ? 'border-emerald-500 bg-emerald-50/50'
              : 'border-slate-300 hover:border-emerald-400 bg-slate-50/50'
          }`}
        >
          <input
            aria-label="Upload waste photograph"
            ref={fileInputRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            className="hidden"
            onChange={(e) => validateAndSet(e.target.files?.[0])}
          />
          <div className="flex flex-col items-center justify-center space-y-2 text-slate-500">
            <div className="w-12 h-12 rounded-full bg-emerald-100/80 text-emerald-700 flex items-center justify-center">
              <UploadCloud className="w-6 h-6" />
            </div>
            <div className="text-sm">
              <span className="font-semibold text-emerald-700">Click to upload</span> or drag and drop
            </div>
            <p className="text-xs text-slate-400">JPG, PNG, or WEBP up to 5 MB</p>
          </div>
        </div>
      )}

      {error && (
        <div className="flex items-center space-x-1.5 text-xs text-red-600 mt-1">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}

