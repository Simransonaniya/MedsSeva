/**
 * MedsSeva Chatbot Backend API Client
 * Compatible with React, Next.js, Vue, React Native, or Vanilla JavaScript
 */

const DEFAULT_BASE_URL = 'http://localhost:8000';

export class MedsSevaChatbot {
  constructor(baseUrl = DEFAULT_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  /**
   * Send chat message to chatbot API
   */
  async sendMessage({ message, sessionId = null, userId = null }) {
    const response = await fetch(`${this.baseUrl}/api/v1/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message,
        session_id: sessionId,
        user_id: userId,
      }),
    });
    if (!response.ok) {
      throw new Error(`Chat API error: ${response.status} ${response.statusText}`);
    }
    return await response.json();
  }

  /**
   * Get list of all lab tests
   */
  async listTests(limit = 100) {
    const response = await fetch(`${this.baseUrl}/api/v1/tests?limit=${limit}`);
    if (!response.ok) throw new Error(`List tests error: ${response.statusText}`);
    return await response.json();
  }

  /**
   * Search lab tests catalog
   */
  async searchTests(query) {
    const response = await fetch(`${this.baseUrl}/api/v1/tests/search?q=${encodeURIComponent(query)}`);
    if (!response.ok) throw new Error(`Search tests error: ${response.statusText}`);
    return await response.json();
  }

  /**
   * Get tests by category (e.g. 'Fever', 'Diabetes', 'Blood', 'Thyroid')
   */
  async getTestsByCategory(category) {
    const response = await fetch(`${this.baseUrl}/api/v1/tests/category/${encodeURIComponent(category)}`);
    if (!response.ok) throw new Error(`Category tests error: ${response.statusText}`);
    return await response.json();
  }

  /**
   * Create lab test booking
   */
  async createBooking(bookingData) {
    const response = await fetch(`${this.baseUrl}/api/v1/bookings`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(bookingData),
    });
    if (!response.ok) throw new Error(`Create booking error: ${response.statusText}`);
    return await response.json();
  }
}
