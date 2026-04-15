const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function sendAgentMessage(payload) {
  const response = await fetch(`${API_URL}/api/agent/message`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || 'Failed to process AI message');
  }

  return response.json();
}

export async function saveInteraction(payload) {
  const response = await fetch(`${API_URL}/api/interactions/save`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || 'Failed to save interaction');
  }

  return response.json();
}
