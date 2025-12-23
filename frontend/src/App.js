import React, { useState, useRef, useEffect } from 'react';
import './App.css';

function App() {
  const [files, setFiles] = useState([]);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState('');
  const [darkMode, setDarkMode] = useState(false);
  const [selectedAction, setSelectedAction] = useState('chat');
  const [numQuestions, setNumQuestions] = useState(5);
  const [focusPoints, setFocusPoints] = useState('');
  const messagesEndRef = useRef(null);

  const API_URL = 'http://localhost:8000';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleFileChange = (e) => {
    setFiles(Array.from(e.target.files));
  };

  const uploadFiles = async () => {
    if (files.length === 0) {
      alert('Please select files to upload');
      return;
    }

    setLoading(true);
    setUploadStatus('Processing documents...');

    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      setUploadStatus(`${data.files_processed} files processed with ${data.framework}`);
      setMessages([{
        type: 'system',
        content: `Successfully processed ${data.files_processed} documents. You can now chat with your documents!`
      }]);
    } catch (error) {
      console.error('Upload error:', error);
      setUploadStatus('Error uploading files');
      alert('Error uploading files. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleChatMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = inputMessage;
    setInputMessage('');
    setMessages(prev => [...prev, { type: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage }),
      });
      const data = await response.json();
      setMessages(prev => [...prev, { type: 'assistant', content: data.response }]);
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [...prev, { 
        type: 'error', 
        content: 'Error: Make sure documents are uploaded and backend is running.' 
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateSummary = async () => {
    setLoading(true);
    setMessages(prev => [...prev, { type: 'user', content: 'Generate summary' }]);

    try {
      const points = focusPoints.split(',').map(p => p.trim()).filter(p => p);
      const response = await fetch(`${API_URL}/generate-summary`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ focus_points: points }),
      });
      const data = await response.json();
      setMessages(prev => [...prev, { type: 'assistant', content: data.summary }]);
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [...prev, { 
        type: 'error', 
        content: 'Error generating summary.' 
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateMCQ = async () => {
    setLoading(true);
    setMessages(prev => [...prev, { type: 'user', content: `Generate ${numQuestions} MCQ questions` }]);

    try {
      const response = await fetch(`${API_URL}/generate-mcq`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: 'generate mcq', num_questions: numQuestions }),
      });
      const data = await response.json();
      setMessages(prev => [...prev, { type: 'assistant', content: data.mcq_exam }]);
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [...prev, { 
        type: 'error', 
        content: 'Error generating MCQ.' 
      }]);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = async () => {
    if (!window.confirm('Clear all documents and chat history?')) return;
    
    try {
      await fetch(`${API_URL}/clear`, { method: 'DELETE' });
      setMessages([]);
      setFiles([]);
      setUploadStatus('');
      setMessages([{ type: 'system', content: 'All data cleared. Upload new documents to start.' }]);
    } catch (error) {
      console.error('Clear error:', error);
    }
  };

  return (
    <div className={`App ${darkMode ? 'dark-mode' : 'light-mode'}`}>
      {/* Theme Toggle */}
      <button className="theme-toggle" onClick={() => setDarkMode(!darkMode)}>
        {darkMode ? 'Light' : 'Dark'}
      </button>

      {/* Main Container */}
      <div className="main-container">
        
        {/* Left Panel - Upload Documents */}
        <div className="left-panel panel">
          <div className="panel-header">
            <h2>Upload Resources</h2>
          </div>
          <div className="panel-content">
            <div className="upload-zone">
              <input
                type="file"
                multiple
                accept=".pdf,.txt,.png,.jpg,.jpeg"
                onChange={handleFileChange}
                className="file-input"
                id="file-upload"
              />
              <label htmlFor="file-upload" className="file-label">
                <span>Choose Files</span>
              </label>
              
              {files.length > 0 && (
                <div className="selected-files">
                  <p className="files-count">{files.length} file(s) selected</p>
                  {files.map((file, idx) => (
                    <div key={idx} className="file-item">
                      <span className="file-name">{file.name}</span>
                    </div>
                  ))}
                </div>
              )}
              
              <button 
                onClick={uploadFiles} 
                disabled={loading || files.length === 0}
                className="btn btn-upload"
              >
                {loading ? 'Processing...' : 'Upload & Process'}
              </button>
              
              {uploadStatus && (
                <div className="upload-status">{uploadStatus}</div>
              )}
            </div>

            <button onClick={clearChat} className="btn btn-clear">
              Clear All Data
            </button>
          </div>
        </div>

        {/* Center Panel - Chat Interface */}
        <div className="center-panel panel">
          <div className="panel-header">
            <h2>MNLM | MyNotebookLM</h2>
            <span className="status-badge">FAISS + Ollama</span>
          </div>
          
          <div className="chat-container">
            <div className="messages-area">
              {messages.length === 0 ? (
                <div className="welcome-message">
                  <h3>Welcome to Your NotebookLM!</h3>
                  <p>Upload your documents on the left, then start chatting with them.</p>
                  <div className="features">
                    <div className="feature-item">Chat with your documents</div>
                    <div className="feature-item">Generate summaries</div>
                    <div className="feature-item">Create MCQ exams</div>
                  </div>
                </div>
              ) : (
                messages.map((msg, idx) => (
                  <div key={idx} className={`message ${msg.type}`}>
                    <div className="message-label">
                      {msg.type === 'user' ? 'You' : msg.type === 'system' ? 'System' : 'Assistant'}
                    </div>
                    <div className="message-content">
                      <pre>{msg.content}</pre>
                    </div>
                  </div>
                ))
              )}
              {loading && (
                <div className="message assistant">
                  <div className="message-label">Assistant</div>
                  <div className="message-content">
                    <div className="typing-indicator">
                      <span></span><span></span><span></span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {selectedAction === 'chat' && (
              <div className="input-area">
                <input
                  type="text"
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && !loading && handleChatMessage()}
                  placeholder="Type your message here..."
                  className="chat-input"
                  disabled={loading}
                />
                <button 
                  onClick={handleChatMessage} 
                  disabled={loading || !inputMessage.trim()}
                  className="btn btn-send"
                >
                  {loading ? 'Sending...' : 'Send'}
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Right Panel - Actions */}
        <div className="right-panel panel">
          <div className="panel-header">
            <h2>Actions</h2>
          </div>
          <div className="panel-content">
            <div className="action-selector">
              <button
                className={`action-btn ${selectedAction === 'chat' ? 'active' : ''}`}
                onClick={() => setSelectedAction('chat')}
              >
                Chat Mode
              </button>
              
              <button
                className={`action-btn ${selectedAction === 'summary' ? 'active' : ''}`}
                onClick={() => setSelectedAction('summary')}
              >
                Summary
              </button>
              
              <button
                className={`action-btn ${selectedAction === 'mcq' ? 'active' : ''}`}
                onClick={() => setSelectedAction('mcq')}
              >
                MCQ Exam
              </button>
            </div>

            {selectedAction === 'summary' && (
              <div className="action-config">
                <label>Focus Points (optional)</label>
                <input
                  type="text"
                  value={focusPoints}
                  onChange={(e) => setFocusPoints(e.target.value)}
                  placeholder="e.g., methodology, conclusions"
                  className="config-input"
                />
                <small>Separate with commas</small>
                <button 
                  onClick={handleGenerateSummary} 
                  disabled={loading}
                  className="btn btn-action"
                >
                  {loading ? 'Generating...' : 'Generate Summary'}
                </button>
              </div>
            )}

            {selectedAction === 'mcq' && (
              <div className="action-config">
                <label>Number of Questions</label>
                <input
                  type="number"
                  value={numQuestions}
                  onChange={(e) => setNumQuestions(parseInt(e.target.value))}
                  min="1"
                  max="20"
                  className="config-input"
                />
                <button 
                  onClick={handleGenerateMCQ} 
                  disabled={loading}
                  className="btn btn-action"
                >
                  {loading ? 'Generating...' : 'Generate MCQ'}
                </button>
              </div>
            )}

            <div className="action-info">
              {selectedAction === 'chat' && (
                <p>Ask questions about your documents and get AI-powered answers.</p>
              )}
              {selectedAction === 'summary' && (
                <p>Generate a comprehensive summary of all uploaded documents.</p>
              )}
              {selectedAction === 'mcq' && (
                <p>Create multiple-choice questions based on your documents.</p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;