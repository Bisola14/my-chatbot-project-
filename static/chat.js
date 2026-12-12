const form = document.querySelector('#chat-form');
const input = document.querySelector('#message');
const chat = document.querySelector('#chatbox');
const status = document.querySelector('#status');
const send = document.querySelector('#send');
const reset = document.querySelector('#reset');
const suggestions = [...document.querySelectorAll('[data-question]')];
let pending = false;

function bubble(text, role, source) {
  const item = document.createElement('div');
  item.className = 'bubble ' + role;
  item.textContent = text;
  if (source) {
    const label = document.createElement('small');
    label.textContent = source;
    item.append(label);
  }
  chat.append(item);
  chat.scrollTop = chat.scrollHeight;
}
function busy(value) {
  pending = value;
  [send, reset, ...suggestions].forEach(button => button.disabled = value);
}
async function ask(message) {
  if (pending || !message.trim()) return;
  busy(true);
  input.value = '';
  bubble(message.trim(), 'user');
  status.textContent = 'Preparing a reply…';
  try {
    const response = await fetch('/api/chat', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: message.trim()})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Request failed');
    bubble(data.reply, 'bot', data.source);
  } catch (error) {
    bubble('Unable to get a reply. Please try again.', 'bot');
  } finally {
    status.textContent = '';
    busy(false);
    input.focus();
  }
}
form.addEventListener('submit', event => {
  event.preventDefault();
  ask(input.value);
});
suggestions.forEach(button => button.addEventListener('click', () => ask(button.dataset.question)));
reset.addEventListener('click', async () => {
  if (pending) return;
  busy(true);
  try {
    const response = await fetch('/api/reset', {method: 'POST'});
    if (!response.ok) throw new Error('Reset failed');
    chat.replaceChildren();
    bubble('Hello! How can I help you today?', 'bot');
    status.textContent = '';
  } catch (error) {
    status.textContent = 'Could not reset the chat. Try again.';
  } finally {
    busy(false);
    input.focus();
  }
});
