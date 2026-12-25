import '@testing-library/jest-dom'

// Mock WebSocket for jsdom environment
class MockWebSocket {
  constructor(url) {
    this.url = url
    this.readyState = 1
    setTimeout(() => this.onopen && this.onopen(), 0)
  }
  close() {
    this.readyState = 3
  }
  send() {}
}

globalThis.WebSocket = MockWebSocket
window.HTMLElement.prototype.scrollIntoView = () => {}
