# MedsSeva Frontend Integration Guide

This guide outlines how to connect your **MedsSeva Frontend App** (React, Next.js, React Native, or Vanilla JS) to the **Healthcare Chatbot Backend**.

---

## 1. Backend CORS Configuration

Ensure your backend `.env` allows requests from your frontend origin (e.g., `http://localhost:3000` or `https://medsseva-admin-dashboard.vercel.app`).

In `.env`:
```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://medsseva-admin-dashboard.vercel.app,*
```

---

## 2. Main API Endpoints Summary

Base URL: `http://localhost:8000` (Local) or your deployed backend URL.

| Endpoint | Method | Description |
|---|---|---|
| `/api/v1/chat` | `POST` | Primary Chatbot Endpoint (Symptom-based test recommendation & Q&A) |
| `/api/v1/tests` | `GET` | List all catalog tests |
| `/api/v1/tests/search?q=` | `GET` | Search tests by name/keyword |
| `/api/v1/tests/{id}` | `GET` | Get single test details |
| `/api/v1/tests/category/{cat}` | `GET` | Get tests by category |
| `/api/v1/packages` | `GET` | List health checkup packages |
| `/api/v1/bookings` | `POST` | Create lab test booking |
| `/api/v1/bookings/{id}` | `GET` | Get booking details |
| `/api/v1/bookings/{id}/cancel` | `PATCH` | Cancel a booking |

---

## 3. JavaScript / TypeScript API Client (`medsseva-chatbot-api.js`)

Copy this client module into your MedsSeva frontend project (`src/api/chatbotApi.js`):

```javascript
const API_BASE_URL = process.env.NEXT_PUBLIC_CHATBOT_API_URL || 'http://localhost:8000';

export class MedsSevaChatbotAPI {
  /**
   * Send a message to the Chatbot
   * @param {Object} params
   * @param {string} params.message - User prompt
   * @param {string} [params.sessionId] - Session identifier for history
   * @param {string} [params.userId] - Logged in user ID
   */
  static async sendMessage({ message, sessionId = null, userId = null }) {
    const res = await fetch(`${API_BASE_URL}/api/v1/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message,
        session_id: sessionId,
        user_id: userId,
      }),
    });
    if (!res.ok) throw new Error(`Chatbot error: ${res.statusText}`);
    return await res.json();
  }

  /**
   * Search tests catalog
   * @param {string} query
   */
  static async searchTests(query) {
    const res = await fetch(`${API_BASE_URL}/api/v1/tests/search?q=${encodeURIComponent(query)}`);
    if (!res.ok) throw new Error(`Search error: ${res.statusText}`);
    return await res.json();
  }

  /**
   * Create a booking directly from chatbot recommendation
   * @param {Object} bookingData
   */
  static async createBooking(bookingData) {
    const res = await fetch(`${API_BASE_URL}/api/v1/bookings`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(bookingData),
    });
    if (!res.ok) throw new Error(`Booking error: ${res.statusText}`);
    return await res.json();
  }
}
```

---

## 4. Plug-and-Play React Chatbot Widget (`MedsSevaChatWidget.jsx`)

Include this component anywhere in your React/Next.js MedsSeva app:

```jsx
import React, { useState, useRef, useEffect } from 'react';
import { MedsSevaChatbotAPI } from './chatbotApi';

export function MedsSevaChatWidget({ userId = null, onBookTest = null }) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      sender: 'bot',
      text: 'Hello! I am your MedsSeva Health Assistant. Describe your symptoms or ask about any medical test prices!',
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = async (textToSend = input) => {
    if (!textToSend.trim() || loading) return;

    const userMsg = { sender: 'user', text: textToSend };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const data = await MedsSevaChatbotAPI.sendMessage({
        message: textToSend,
        sessionId,
        userId,
      });

      if (data.session_id) setSessionId(data.session_id);

      const botMsg = {
        sender: 'bot',
        text: data.message,
        recommendations: data.recommendations || [],
        packages: data.packages || [],
        suggestedQuestions: data.suggested_questions || [],
        isEmergency: data.is_emergency || false,
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { sender: 'bot', text: 'Sorry, I am having trouble connecting right now. Please try again.' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ position: 'fixed', bottom: '20px', right: '20px', zIndex: 9999, fontFamily: 'sans-serif' }}>
      {!isOpen ? (
        <button
          onClick={() => setIsOpen(true)}
          style={{
            backgroundColor: '#005853',
            color: '#fff',
            border: 'none',
            borderRadius: '50px',
            padding: '14px 24px',
            fontSize: '15px',
            fontWeight: 'bold',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
          }}
        >
          💬 MedsSeva Assistant
        </button>
      ) : (
        <div
          style={{
            width: '380px',
            height: '540px',
            backgroundColor: '#ffffff',
            borderRadius: '16px',
            boxShadow: '0 8px 24px rgba(0,0,0,0.2)',
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
            border: '1px solid #e0e0e0',
          }}
        >
          {/* Header */}
          <div
            style={{
              backgroundColor: '#005853',
              color: '#fff',
              padding: '16px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div>
              <div style={{ fontWeight: 'bold', fontSize: '16px' }}>MedsSeva Health AI</div>
              <div style={{ fontSize: '12px', opacity: 0.9 }}>Catalog Prices & Symptom Guidance</div>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              style={{ background: 'none', border: 'none', color: '#fff', fontSize: '18px', cursor: 'pointer' }}
            >
              ✕
            </button>
          </div>

          {/* Messages Body */}
          <div style={{ flex: 1, padding: '12px', overflowY: 'auto', backgroundColor: '#f9fbfb' }}>
            {messages.map((m, idx) => (
              <div key={idx} style={{ marginBottom: '12px' }}>
                <div
                  style={{
                    display: 'inline-block',
                    padding: '10px 14px',
                    borderRadius: '12px',
                    maxWidth: '85%',
                    backgroundColor: m.sender === 'user' ? '#005853' : '#eef6f5',
                    color: m.sender === 'user' ? '#fff' : '#333',
                    marginLeft: m.sender === 'user' ? 'auto' : '0',
                    float: m.sender === 'user' ? 'right' : 'left',
                    clear: 'both',
                    fontSize: '14px',
                    lineHeight: '1.4',
                  }}
                >
                  {m.text}
                </div>

                {/* Recommendations Cards */}
                {m.recommendations && m.recommendations.length > 0 && (
                  <div style={{ clear: 'both', paddingTop: '8px' }}>
                    <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#005853', marginBottom: '4px' }}>
                      Recommended Tests:
                    </div>
                    {m.recommendations.map((rec) => (
                      <div
                        key={rec.id}
                        style={{
                          backgroundColor: '#fff',
                          border: '1px solid #cce5e3',
                          borderRadius: '8px',
                          padding: '8px 12px',
                          marginBottom: '6px',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                        }}
                      >
                        <div>
                          <div style={{ fontWeight: 'bold', fontSize: '13px' }}>{rec.name}</div>
                          <div style={{ fontSize: '12px', color: '#005853', fontWeight: 'bold' }}>₹{rec.price}</div>
                        </div>
                        <button
                          onClick={() => onBookTest && onBookTest(rec)}
                          style={{
                            backgroundColor: '#005853',
                            color: '#fff',
                            border: 'none',
                            borderRadius: '6px',
                            padding: '6px 10px',
                            fontSize: '12px',
                            cursor: 'pointer',
                          }}
                        >
                          Book Now
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {loading && <div style={{ clear: 'both', color: '#888', fontSize: '13px' }}>Thinking...</div>}
            <div ref={chatEndRef} />
          </div>

          {/* Input Box */}
          <div style={{ padding: '10px', backgroundColor: '#fff', borderTop: '1px solid #eee', display: 'flex', gap: '6px' }}>
            <input
              type="text"
              placeholder="Ask about symptoms or tests..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              style={{
                flex: 1,
                padding: '10px',
                borderRadius: '8px',
                border: '1px solid #ccc',
                fontSize: '14px',
                outline: 'none',
              }}
            />
            <button
              onClick={() => handleSend()}
              style={{
                backgroundColor: '#005853',
                color: '#fff',
                border: 'none',
                borderRadius: '8px',
                padding: '0 16px',
                fontWeight: 'bold',
                cursor: 'pointer',
              }}
            >
              Send
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
```
