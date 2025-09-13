import React, { useState } from 'react';
import { Upload, FileText, Clock, Star, TrendingUp, User, Mail, Phone, AlertCircle, Loader2, Eye, X } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000';

// Upload Tab Component
const UploadTab = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [error, setError] = useState(null);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file && file.type === 'application/pdf') {
      setSelectedFile(file);
      setError(null);
    } else {
      setError('Please select a valid PDF file');
      setSelectedFile(null);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await fetch(`${API_BASE_URL}/api/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Upload failed');
      }

      const result = await response.json();
      console.log('AI Analysis Result:', result);
      console.log('Extracted Data:', result.extracted_data);
      console.log('LLM Analysis:', result.llm_analysis);
      setAnalysis(result);
    } catch (err) {
      setError('Failed to analyze resume. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const resetUpload = () => {
    setSelectedFile(null);
    setAnalysis(null);
    setError(null);
  };

  if (analysis) {
    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <h2 className="text-2xl font-bold text-gray-800">Resume Analysis Results</h2>
          <button
            onClick={resetUpload}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
          >
            Analyze Another Resume
          </button>
        </div>
        
        <AnalysisDisplay analysis={analysis} />
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div className="text-center">
        <h2 className="text-3xl font-bold text-gray-800 mb-4">Upload Your Resume</h2>
        <p className="text-gray-600">Get AI-powered feedback and suggestions to improve your resume</p>
      </div>

      <div className="bg-white rounded-lg shadow-lg p-8">
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-400 transition-colors">
          <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          <div className="space-y-4">
            <div>
              <label htmlFor="resume-upload" className="cursor-pointer">
                <span className="text-lg font-medium text-gray-700">
                  {selectedFile ? selectedFile.name : 'Choose a PDF file'}
                </span>
              </label>
              <input
                id="resume-upload"
                type="file"
                accept=".pdf"
                onChange={handleFileSelect}
                className="hidden"
              />
            </div>
            
            {selectedFile && (
              <div className="flex items-center justify-center space-x-2 text-green-600">
                <FileText className="h-5 w-5" />
                <span>Ready to analyze</span>
              </div>
            )}
          </div>
        </div>

        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-center space-x-2 text-red-700">
            <AlertCircle className="h-5 w-5" />
            <span>{error}</span>
          </div>
        )}

        <button
          onClick={handleUpload}
          disabled={!selectedFile || loading}
          className="w-full mt-6 px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center justify-center space-x-2"
        >
          {loading ? (
            <>
              <Loader2 className="h-5 w-5 animate-spin" />
              <span>Analyzing Resume...</span>
            </>
          ) : (
            <>
              <TrendingUp className="h-5 w-5" />
              <span>Analyze Resume</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
};

// History Tab Component
const HistoryTab = () => {
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedResume, setSelectedResume] = useState(null);
  const [showModal, setShowModal] = useState(false);

  React.useEffect(() => {
    fetchResumes();
  }, []);

  const fetchResumes = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/resumes`);
      if (response.ok) {
        const data = await response.json();
        setResumes(data);
      }
    } catch (err) {
      console.error('Failed to fetch resumes:', err);
    } finally {
      setLoading(false);
    }
  };

  const viewDetails = async (resumeId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/resumes/${resumeId}`);
      if (response.ok) {
        const data = await response.json();
        setSelectedResume(data);
        setShowModal(true);
      }
    } catch (err) {
      console.error('Failed to fetch resume details:', err);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-800">Resume History</h2>
      
      {resumes.length === 0 ? (
        <div className="text-center py-12">
          <FileText className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          <p className="text-gray-600">No resumes analyzed yet. Upload your first resume to get started!</p>
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Name</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Email</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Phone</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Uploaded</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {resumes.map((resume) => (
                <tr key={resume.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {resume.name || 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {resume.email || 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {resume.phone || 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {new Date(resume.uploaded_at).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => viewDetails(resume.id)}
                      className="text-blue-600 hover:text-blue-900 flex items-center space-x-1"
                    >
                      <Eye className="h-4 w-4" />
                      <span>View Details</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {showModal && selectedResume && (
        <ResumeDetailModal
          resume={selectedResume}
          onClose={() => {
            setShowModal(false);
            setSelectedResume(null);
          }}
        />
      )}
    </div>
  );
};

// Resume Detail Modal Component
const ResumeDetailModal = ({ resume, onClose }) => {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6 border-b border-gray-200 flex justify-between items-center">
          <h3 className="text-lg font-medium text-gray-900">Resume Analysis Details</h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            <X className="h-6 w-6" />
          </button>
        </div>
        <div className="p-6">
          <AnalysisDisplay analysis={resume} />
        </div>
      </div>
    </div>
  );
};

// Analysis Display Component
const AnalysisDisplay = ({ analysis }) => {
  const extractedData = typeof analysis.extracted_data === 'string' 
    ? JSON.parse(analysis.extracted_data) 
    : analysis.extracted_data;
  
  const llmAnalysis = typeof analysis.llm_analysis === 'string'
    ? JSON.parse(analysis.llm_analysis)
    : analysis.llm_analysis;

  return (
    <div className="space-y-6">
      {/* Personal Information */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
          <User className="h-5 w-5 mr-2 text-blue-500" />
          Personal Information
        </h3>
        <div className="grid md:grid-cols-3 gap-4">
          <div className="flex items-center space-x-2">
            <User className="h-4 w-4 text-gray-400" />
            <span className="text-sm text-gray-600">Name:</span>
            <span className="text-sm font-medium">{extractedData?.name || 'N/A'}</span>
          </div>
          <div className="flex items-center space-x-2">
            <Mail className="h-4 w-4 text-gray-400" />
            <span className="text-sm text-gray-600">Email:</span>
            <span className="text-sm font-medium">{extractedData?.email || 'N/A'}</span>
          </div>
          <div className="flex items-center space-x-2">
            <Phone className="h-4 w-4 text-gray-400" />
            <span className="text-sm text-gray-600">Phone:</span>
            <span className="text-sm font-medium">{extractedData?.phone || 'N/A'}</span>
          </div>
        </div>
      </div>

      {/* Resume Rating */}
      <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
          <Star className="h-5 w-5 mr-2 text-yellow-500" />
          Resume Rating
        </h3>
        <div className="flex items-center space-x-4">
          <div className="text-3xl font-bold text-blue-600">
            {llmAnalysis?.resume_rating || extractedData?.resume_rating || 'N/A'}/10
          </div>
          <div className="flex-1">
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full transition-all duration-500"
                style={{ 
                  width: `${((llmAnalysis?.resume_rating || extractedData?.resume_rating || 0) / 10) * 100}%` 
                }}
              ></div>
            </div>
          </div>
        </div>
      </div>

      {/* Skills */}
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Core Skills</h3>
          <div className="flex flex-wrap gap-2">
            {extractedData?.core_skills?.map((skill, index) => (
              <span key={index} className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                {skill}
              </span>
            )) || <span className="text-gray-500">No core skills extracted</span>}
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Soft Skills</h3>
          <div className="flex flex-wrap gap-2">
            {extractedData?.soft_skills?.map((skill, index) => (
              <span key={index} className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm">
                {skill}
              </span>
            )) || <span className="text-gray-500">No soft skills extracted</span>}
          </div>
        </div>
      </div>

      {/* Analysis and Feedback */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
          <TrendingUp className="h-5 w-5 mr-2 text-green-500" />
          Areas for Improvement
        </h3>
        <div className="prose prose-sm max-w-none">
          <p className="text-gray-700 leading-relaxed">
            {llmAnalysis?.improvement_areas || extractedData?.improvement_areas || 'No improvement suggestions available.'}
          </p>
        </div>
      </div>

      {/* Upskill Suggestions */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
          <TrendingUp className="h-5 w-5 mr-2 text-purple-500" />
          Recommended Skills to Learn
        </h3>
        <div className="space-y-3">
          {(llmAnalysis?.upskill_suggestions || extractedData?.upskill_suggestions || []).map((suggestion, index) => (
            <div key={index} className="p-3 bg-purple-50 rounded-lg border-l-4 border-purple-400">
              <p className="text-gray-700 text-sm">{suggestion}</p>
            </div>
          )) || <p className="text-gray-500">No upskill suggestions available.</p>}
        </div>
      </div>
    </div>
  );
};

// Main App Component
const App = () => {
  const [activeTab, setActiveTab] = useState('upload');

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-2">
              <FileText className="h-8 w-8 text-blue-500" />
              <h1 className="text-2xl font-bold text-gray-900">Smart Resume Analyzer</h1>
            </div>
            <div className="flex space-x-1 bg-gray-200 rounded-lg p-1">
              <button
                onClick={() => setActiveTab('upload')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  activeTab === 'upload'
                    ? 'bg-white text-blue-600 shadow'
                    : 'text-gray-600 hover:text-gray-800'
                }`}
              >
                <Upload className="h-4 w-4 inline mr-2" />
                Upload
              </button>
              <button
                onClick={() => setActiveTab('history')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  activeTab === 'history'
                    ? 'bg-white text-blue-600 shadow'
                    : 'text-gray-600 hover:text-gray-800'
                }`}
              >
                <Clock className="h-4 w-4 inline mr-2" />
                History
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'upload' ? <UploadTab /> : <HistoryTab />}
      </main>
    </div>
  );
};

export default App;
