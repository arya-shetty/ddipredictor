import { useState } from 'react'
import './App.css'

function App() {
  const [id1, setId1] = useState('')
  const [id2, setId2] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handlePredict = async (e) => {
    e.preventDefault()
    if (!id1 || !id2) {
      setError("Please enter both Drug IDs")
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch('http://localhost:8001/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          drug_id_1: id1,
          drug_id_2: id2,
        }),
      })

      if (!response.ok) {
        throw new Error(`Error: ${response.statusText}`)
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err.message || "Failed to connect to backend")
    } finally {
      setLoading(false)
    }
  }

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'Severe': return '#e74c3c' // Red
      case 'Moderate': return '#e67e22' // Orange
      case 'Mild': return '#27ae60' // Green
      default: return '#7f8c8d' // Grey
    }
  }

  return (
    <div className="container">
      <h1>DDI Severity Predictor</h1>

      <div className="card input-card">
        <form onSubmit={handlePredict}>
          <div className="form-group">
            <label>Drug ID 1</label>
            <input
              type="text"
              value={id1}
              onChange={(e) => setId1(e.target.value)}
              placeholder="e.g. CID000002173"
            />
          </div>

          <div className="form-group">
            <label>Drug ID 2</label>
            <input
              type="text"
              value={id2}
              onChange={(e) => setId2(e.target.value)}
              placeholder="e.g. CID000003345"
            />
          </div>

          <button type="submit" disabled={loading}>
            {loading ? 'Predicting...' : 'Predict Severity'}
          </button>
        </form>
        {error && <div className="error-msg">{error}</div>}
      </div>

      {result && (
        <>
          {/* Prediction Result Card */}
          <div className="card result-card">
            <h2>Prediction Result</h2>

            <div className="severity-display">
              <span className="severity-label">DDI Severity Class</span>
              <div className="severity-badge" style={{ backgroundColor: getSeverityColor(result.predicted_severity) }}>
                {result.predicted_severity}
              </div>
              <div className="confidence-display">
                <span className="confidence-value">{(result.confidence * 100).toFixed(1)}%</span>
                <span className="confidence-label">Confidence</span>
              </div>
            </div>
          </div>

          {/* LLM Explanation Card - Separate Section */}
          {result.explanation && (
            <div className="card explanation-card">
              <div className="explanation-header">
                <span className="explanation-icon">🧠</span>
                <h2>AI Explanation</h2>
              </div>
              <div className="explanation-content">
                {result.explanation}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

export default App
