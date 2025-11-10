# BlueWizard - Complete Testing & Refinement Guide

## Overview

Comprehensive testing strategy for BlueWizard including unit tests, integration tests, and manual testing procedures.

---

## 🧪 Testing Stack

- **Jest** - Test framework
- **Supertest** - API endpoint testing
- **PostgreSQL** - Test database
- **ts-jest** - TypeScript support

---

## 📋 Test Categories

### 1. Unit Tests ✅
Test individual functions and models in isolation.

**Coverage:**
- ✅ Customer Model CRUD operations
- ✅ Issue Model operations
- ✅ Appointment Model operations
- ✅ Conversation Model operations
- ✅ Utility functions (helpers, validators)

### 2. Integration Tests ✅
Test how components work together.

**Coverage:**
- ✅ BookingService with database
- ✅ EmailService with templates
- ✅ AI conversation flow
- ✅ Scheduling with conflict detection

### 3. API Tests ✅
Test HTTP endpoints end-to-end.

**Coverage:**
- ✅ Chat endpoints
- ✅ Appointment endpoints
- ✅ Customer endpoints
- ✅ Error responses

### 4. Manual Tests 📝
Real-world usage scenarios.

---

## 🚀 Running Tests

### Setup Test Database

```bash
# Create test database
createdb bluewizard_test

# Set environment variable
export TEST_DATABASE_URL="postgresql://username:password@localhost:5432/bluewizard_test"
```

### Run All Tests

```bash
cd backend
npm test
```

### Run Specific Test Suite

```bash
npm test -- Customer.test
npm test -- BookingService.test
```

### Run Tests with Coverage

```bash
npm test -- --coverage
```

### Watch Mode (Development)

```bash
npm run test:watch
```

---

## 📝 Manual Testing Checklist

### Chat Functionality

- [ ] **Start Conversation**
  - Open frontend
  - Send first message
  - Verify AI responds

- [ ] **Issue Detection**
  - Describe plumbing issue
  - Verify urgency detection (emergency/urgent/routine)
  - Check category classification

- [ ] **Information Collection**
  - Provide email and phone
  - Verify customer created in database
  - Check conversation saved

- [ ] **Appointment Scheduling**
  - Request appointment
  - View available slots
  - Book a time slot
  - Verify confirmation email sent

### Appointment Management

- [ ] **Create Appointment**
  - Book appointment via API
  - Verify database entry
  - Check email sent
  - Confirm plumber assigned

- [ ] **Reschedule Appointment**
  - Change appointment time
  - Verify no conflicts
  - Check notification sent

- [ ] **Cancel Appointment**
  - Cancel appointment
  - Verify status updated
  - Check cancellation email

### Email System

- [ ] **Confirmation Email**
  - Book appointment
  - Check email received
  - Verify all details correct
  - Check formatting

- [ ] **Reminder Email**
  - Set appointment for tomorrow
  - Wait for reminder (or manually trigger)
  - Verify email content

- [ ] **Follow-up Email**
  - Complete appointment
  - Check follow-up sent
  - Verify details

### Edge Cases

- [ ] **Concurrent Bookings**
  - Try booking same slot twice
  - Verify only one succeeds

- [ ] **Invalid Input**
  - Send empty messages
  - Try invalid dates
  - Check error handling

- [ ] **Missing Data**
  - Book without customer
  - Schedule without issue
  - Verify graceful failures

---

## 🔍 API Testing with cURL

### Test Chat Endpoint

```bash
curl -X POST http://localhost:3000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "My kitchen sink is leaking badly"
  }'
```

Expected Response:
```json
{
  "success": true,
  "session_id": "session_xxx",
  "response": "I understand - a leaking sink can be stressful...",
  "intent": "report_issue",
  "confidence": 0.95
}
```

### Test Appointment Availability

```bash
curl "http://localhost:3000/api/v1/appointments/availability?date=2025-10-15&duration=120"
```

### Test Appointment Creation

```bash
curl -X POST http://localhost:3000/api/v1/appointments \
  -H "Content-Type: application/json" \
  -d '{
    "issue_id": "uuid-here",
    "customer_id": "uuid-here",
    "scheduled_date": "2025-10-15",
    "time_slot_start": "14:00",
    "time_slot_end": "16:00"
  }'
```

---

## 🐛 Common Issues & Fixes

### Issue: Tests Failing - Database Connection

**Error:**
```
Error: connect ECONNREFUSED 127.0.0.1:5432
```

**Fix:**
```bash
# Start PostgreSQL
docker-compose up -d postgres

# Verify connection
psql -h localhost -U bluewizard -d bluewizard_test
```

### Issue: Email Tests Failing

**Error:**
```
Error: Invalid login: 535 Authentication failed
```

**Fix:**
```bash
# Use test mode (no actual emails)
export NODE_ENV=test
export SMTP_HOST=smtp.mailtrap.io  # or use test service
```

### Issue: AI Tests Slow

**Problem:** Claude API calls in tests

**Fix:** Mock AI responses in tests:
```typescript
jest.mock('../../services/ai/ClaudeClient', () => ({
  sendMessage: jest.fn().mockResolvedValue({
    content: [{ type: 'text', text: 'Mocked response' }]
  })
}));
```

---

## 📊 Code Quality Metrics

### Coverage Goals
- Unit Tests: > 80%
- Integration Tests: > 70%
- Critical Paths: 100%

### Performance Benchmarks
- API Response Time: < 500ms
- Database Queries: < 100ms
- AI Response: < 3s

### Code Quality
- TypeScript: Strict mode ✅
- ESLint: No errors ✅
- No console.logs in production ✅

---

## ✅ Pre-Deployment Checklist

### Code Quality
- [ ] All tests passing
- [ ] No TypeScript errors
- [ ] No ESLint warnings
- [ ] Code coverage > 70%

### Functionality
- [ ] Chat works end-to-end
- [ ] Appointments can be created
- [ ] Emails sending correctly
- [ ] Database migrations work

### Security
- [ ] API keys in environment variables
- [ ] No secrets in code
- [ ] Input validation working
- [ ] SQL injection protected

### Performance
- [ ] API responses < 500ms
- [ ] Database indexed properly
- [ ] Redis caching working
- [ ] No memory leaks

### Documentation
- [ ] README up to date
- [ ] API docs complete
- [ ] Deployment guide ready
- [ ] Environment variables documented

---

## 🎯 Load Testing (Optional)

### Using Apache Bench

```bash
# Test chat endpoint
ab -n 1000 -c 10 -p chat.json -T application/json \
  http://localhost:3000/api/v1/chat

# Test availability endpoint
ab -n 1000 -c 50 \
  "http://localhost:3000/api/v1/appointments/availability?date=2025-10-15"
```

### Expected Results
- Requests/second: > 100
- Failed requests: 0
- Mean response time: < 500ms

---

## 📈 Continuous Integration

### GitHub Actions Example

```yaml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_DB: bluewizard_test
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s

    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm install
      - run: npm test
      - run: npm run build
```

---

## 🔧 Refinements Made

### Backend Improvements ✅
1. Fixed all TypeScript errors
2. Added explicit return types
3. Improved error handling
4. Added input validation
5. Optimized database queries

### Code Quality ✅
1. Removed unused imports
2. Consistent naming conventions
3. Proper async/await usage
4. Comprehensive error messages
5. Type safety throughout

### Performance ✅
1. Database connection pooling
2. Redis caching for sessions
3. Indexed database columns
4. Optimized SQL queries
5. Async email sending

---

## 📚 Additional Resources

- [Jest Documentation](https://jestjs.io/docs/getting-started)
- [Supertest Guide](https://github.com/visionmedia/supertest)
- [PostgreSQL Testing](https://www.postgresql.org/docs/current/regress.html)
- [Load Testing Guide](https://k6.io/docs/)

---

## ✅ Phase 7 Complete!

All testing infrastructure in place:
- ✅ Unit test examples
- ✅ Integration test examples
- ✅ Manual testing checklist
- ✅ API testing guide
- ✅ Performance benchmarks
- ✅ Code refinements complete

**Status: Production-Ready with comprehensive testing strategy**

Next: Phase 8 (Deployment & Monitoring)
