import React, { useState, useRef } from "react";
import axios from "axios";
import jsPDF from "jspdf";
import html2canvas from "html2canvas";

export default function App() {
  const [requirement, setRequirement] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const reportRef = useRef();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!requirement || !file) {
      setError("Please provide both requirement and ZIP file.");
      return;
    }
    setError("");
    setLoading(true);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("requirement", requirement);
      formData.append("file", file);

      const res = await axios.post("http://127.0.0.1:8000/analyze", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setResult(res.data);
    } catch (err) {
      console.error(err);
      setError("⚠️ Error analyzing impact. Check backend connection.");
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = async () => {
    const element = reportRef.current;
    const canvas = await html2canvas(element, { scale: 2 });
    const imgData = canvas.toDataURL("image/png");
    const pdf = new jsPDF("p", "mm", "a4");
    const width = pdf.internal.pageSize.getWidth();
    const height = (canvas.height * width) / canvas.width;
    pdf.addImage(imgData, "PNG", 0, 0, width, height);
    pdf.save("AI_Impact_Report.pdf");
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-black to-gray-800 text-white flex flex-col items-center justify-start p-8 font-sans">
      {/* 🔥 Glowing Title */}
      <h1 className="text-4xl font-extrabold mb-8 text-center text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-blue-500 to-purple-500 animate-pulse drop-shadow-[0_0_15px_rgba(59,130,246,0.6)]">
        ⚡ AI System Impact Analyzer v6
      </h1>

      {/* 🧩 Input Form */}
      <form
        onSubmit={handleSubmit}
        className="bg-white/10 backdrop-blur-lg border border-white/20 p-6 rounded-2xl shadow-2xl w-full max-w-2xl transition-transform hover:scale-[1.01]"
      >
        <label className="block text-sm font-semibold mb-2 text-gray-300">
          Requirement
        </label>
        <textarea
          className="w-full p-3 rounded-lg bg-black/30 border border-gray-700 text-gray-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
          rows="3"
          value={requirement}
          onChange={(e) => setRequirement(e.target.value)}
          placeholder="e.g., Add biometric login for patient portal"
        ></textarea>

        <label className="block mt-4 text-sm font-semibold mb-2 text-gray-300">
          Upload Code ZIP
        </label>
        <input
          type="file"
          accept=".zip"
          className="w-full text-sm text-gray-400"
          onChange={(e) => setFile(e.target.files[0])}
        />

        <button
          type="submit"
          disabled={loading}
          className="mt-5 w-full bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white font-semibold py-2 px-4 rounded-lg transition-transform hover:scale-[1.02] shadow-lg"
        >
          {loading ? "Analyzing..." : "Analyze Impact"}
        </button>
      </form>

      {/* ⚠️ Error Message */}
      {error && (
        <p className="mt-4 text-red-400 font-medium text-center animate-pulse">
          {error}
        </p>
      )}

      {/* 🔄 Animated Loader */}
      {loading && (
        <div className="mt-10 flex flex-col items-center space-y-4">
          <div className="w-16 h-16 border-4 border-blue-400 border-dashed rounded-full animate-spin"></div>
          <p className="text-blue-400 text-lg animate-pulse">
            🔍 Analyzing code and reasoning...
          </p>
        </div>
      )}

      {/* ✅ AI Report */}
      {result && (
        <div
          ref={reportRef}
          className="bg-white/10 backdrop-blur-lg border border-white/20 mt-10 p-6 rounded-2xl shadow-2xl w-full max-w-3xl text-gray-100 transition-all"
        >
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-2xl font-bold text-green-400 drop-shadow-[0_0_10px_rgba(74,222,128,0.6)]">
              ✅ Analysis Result
            </h2>
            <button
              onClick={handleExportPDF}
              className="bg-green-500 hover:bg-green-600 text-white py-1 px-3 rounded-lg text-sm transition-transform hover:scale-[1.05]"
            >
              🧾 Export PDF
            </button>
          </div>

          <p>
            <strong>Classification:</strong> {result.classification}
          </p>
          <p>
            <strong>Impact Level:</strong> {result.impact_level}
          </p>
          <p className="mt-2">
            <strong>Summary:</strong> {result.summary}
          </p>

          {result.affected_files?.length > 0 && (
            <div className="mt-4">
              <strong>Affected Files:</strong>
              <ul className="list-disc list-inside text-gray-300 ml-4">
                {result.affected_files.map((f, i) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            </div>
          )}

          {result.reasoning?.length > 0 && (
            <div className="mt-4">
              <strong>Reasoning:</strong>
              <ul className="list-disc list-inside text-gray-300 ml-4">
                {result.reasoning.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
            </div>
          )}

          {result.suggested_changes?.length > 0 && (
            <div className="mt-4">
              <strong>Suggested Changes:</strong>
              <ul className="list-disc list-inside text-gray-300 ml-4">
                {result.suggested_changes.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
