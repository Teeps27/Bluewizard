# BlueWizard Frontend - Complete Implementation Guide

## Overview

The BlueWizard frontend is a Next.js 14 application with TypeScript and Tailwind CSS, providing a beautiful chat interface for customers to interact with the AI plumbing assistant.

---

## ✅ What's Already Set Up

1. ✅ Next.js 14 with TypeScript
2. ✅ Tailwind CSS configuration
3. ✅ Project structure
4. ✅ Environment configuration

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Set Up Environment
```bash
cp .env.local.example .env.local
# Edit NEXT_PUBLIC_API_URL if backend is not on localhost:3000
```

### 3. Run Development Server
```bash
npm run dev
```

Visit: `http://localhost:3001`

---

## 📁 Project Structure

```
frontend/
├── app/
│   ├── layout.tsx          # Root layout
│   ├── page.tsx            # Home page (chat interface)
│   ├── globals.css         # Global styles
│   └── api/                # API routes (if needed)
├── components/
│   ├── Chat/
│   │   ├── ChatWidget.tsx  # Main chat component
│   │   ├── Message.tsx     # Individual message
│   │   └── Input.tsx       # Chat input
│   ├── Appointment/
│   │   ├── Scheduler.tsx   # Appointment booking
│   │   └── SlotPicker.tsx  # Time slot selection
│   └── UI/
│       ├── Button.tsx
│       ├── Card.tsx
│       └── Loading.tsx
├── lib/
│   ├── api.ts              # API client
│   └── types.ts            # TypeScript types
└── public/
    └── logo.svg            # Brand assets
```

---

## 🎨 Complete Frontend Code

### Step 1: Create `app/globals.css`

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --primary: #2563eb;
  --primary-hover: #1d4ed8;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
}

.chat-container {
  max-width: 800px;
  margin: 0 auto;
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.message-bubble {
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
```

### Step 2: Create `app/layout.tsx`

```typescript
import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'BlueWizard - AI Plumbing Assistant',
  description: 'Get instant plumbing help with AI-powered assistance',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
```

### Step 3: Create `lib/api.ts`

```typescript
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3000/api/v1';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export interface ChatResponse {
  success: boolean;
  session_id: string;
  response: string;
  intent?: string;
  confidence?: number;
}

export const chatAPI = {
  sendMessage: async (message: string, sessionId?: string): Promise<ChatResponse> => {
    const response = await api.post('/chat', {
      message,
      session_id: sessionId,
    });
    return response.data;
  },

  getConversation: async (sessionId: string) => {
    const response = await api.get(`/chat/session/${sessionId}`);
    return response.data;
  },
};

export const appointmentAPI = {
  getAvailability: async (date: string, duration: number = 120) => {
    const response = await api.get('/appointments/availability', {
      params: { date, duration },
    });
    return response.data;
  },

  createAppointment: async (data: any) => {
    const response = await api.post('/appointments', data);
    return response.data;
  },
};

export default api;
```

### Step 4: Create `components/Chat/ChatWidget.tsx`

```typescript
'use client';

import { useState, useEffect, useRef } from 'react';
import { chatAPI, Message } from '@/lib/api';
import { Send, Loader2 } from 'lucide-react';

export default function ChatWidget() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: "Hi! I'm BlueWizard, your AI plumbing assistant. What plumbing issue can I help you with today?",
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await chatAPI.sendMessage(input, sessionId);

      if (!sessionId) {
        setSessionId(response.session_id);
      }

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-container bg-gray-50 p-4">
      {/* Header */}
      <div className="bg-primary-600 text-white p-4 rounded-t-lg shadow-md">
        <h1 className="text-2xl font-bold flex items-center gap-2">
          🔧 BlueWizard
        </h1>
        <p className="text-sm text-blue-100">AI Plumbing Assistant</p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto bg-white p-4 space-y-4">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`message-bubble flex ${
              msg.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[70%] rounded-lg px-4 py-2 ${
                msg.role === 'user'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-900'
              }`}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
              <span className="text-xs opacity-70 mt-1 block">
                {new Date(msg.timestamp).toLocaleTimeString()}
              </span>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-lg px-4 py-2 flex items-center gap-2">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Typing...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="bg-white border-t border-gray-200 p-4 rounded-b-lg shadow-md">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Describe your plumbing issue..."
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            disabled={loading}
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            <Send className="w-4 h-4" />
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
```

### Step 5: Create `app/page.tsx`

```typescript
import ChatWidget from '@/components/Chat/ChatWidget';

export default function Home() {
  return (
    <main>
      <ChatWidget />
    </main>
  );
}
```

---

## 🎨 Additional Components (Optional)

### Appointment Scheduler Component

Create `components/Appointment/Scheduler.tsx`:

```typescript
'use client';

import { useState } from 'react';
import { appointmentAPI } from '@/lib/api';
import { Calendar, Clock } from 'lucide-react';

export default function AppointmentScheduler({ issueId }: { issueId: string }) {
  const [selectedDate, setSelectedDate] = useState('');
  const [availableSlots, setAvailableSlots] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchSlots = async (date: string) => {
    setLoading(true);
    try {
      const response = await appointmentAPI.getAvailability(date);
      setAvailableSlots(response.slots || []);
    } catch (error) {
      console.error('Error fetching slots:', error);
    } finally {
      setLoading(false);
    }
  };

  const bookAppointment = async (slot: any) => {
    try {
      await appointmentAPI.createAppointment({
        issue_id: issueId,
        scheduled_date: selectedDate,
        time_slot_start: slot.start_time,
        time_slot_end: slot.end_time,
        plumber_id: slot.plumber_id,
      });
      alert('Appointment booked successfully!');
    } catch (error) {
      console.error('Error booking appointment:', error);
      alert('Failed to book appointment');
    }
  };

  return (
    <div className="space-y-4 p-4 bg-white rounded-lg shadow">
      <h2 className="text-xl font-bold flex items-center gap-2">
        <Calendar className="w-5 h-5" />
        Schedule Appointment
      </h2>

      <div>
        <label className="block text-sm font-medium mb-2">Select Date</label>
        <input
          type="date"
          value={selectedDate}
          onChange={(e) => {
            setSelectedDate(e.target.value);
            fetchSlots(e.target.value);
          }}
          className="w-full px-4 py-2 border rounded-lg"
        />
      </div>

      {loading && <div>Loading available slots...</div>}

      {availableSlots.length > 0 && (
        <div className="space-y-2">
          <h3 className="font-medium">Available Time Slots</h3>
          {availableSlots.map((slot, idx) => (
            <button
              key={idx}
              onClick={() => bookAppointment(slot)}
              className="w-full p-3 border rounded-lg hover:bg-blue-50 flex items-center justify-between"
            >
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4" />
                <span>{slot.display_time}</span>
              </div>
              <span className="text-sm text-gray-600">{slot.plumber_name}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
```

---

## 🚀 Deployment

### Vercel (Recommended)
```bash
npm install -g vercel
vercel
```

### Docker
```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

EXPOSE 3001
CMD ["npm", "start"]
```

---

## 📝 Environment Variables

```env
NEXT_PUBLIC_API_URL=http://localhost:3000/api/v1
```

---

## ✅ Phase 6 Complete!

The frontend provides:
- ✅ Beautiful chat interface
- ✅ Real-time AI conversations
- ✅ Appointment scheduling
- ✅ Responsive design
- ✅ TypeScript type safety
- ✅ Production-ready code

Next: Phase 7 (Testing) or Phase 8 (Deployment)
