const display = document.getElementById('display');
const keys = document.querySelector('.keys');

let expr = '';

function render() {
  display.textContent = expr === '' ? '0' : expr;
}

function append(value) {
  // prevent multiple leading zeros
  if (expr === '0' && value === '0') return;
  if (expr === '0' && value !== '.') expr = value;
  else expr += value;
  render();
}

function backspace() {
  expr = expr.slice(0, -1);
  render();
}

function clearAll() {
  expr = '';
  render();
}

async function evaluate() {
  if (!expr) return;
  display.textContent = '…';
  try {
    const res = await fetch('/api/calc', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ expression: expr })
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      display.textContent = 'Error';
      console.error('Calc error', err);
      return;
    }

    const data = await res.json();
    expr = String(data.result);
    render();
  } catch (err) {
    display.textContent = 'Network';
    console.error(err);
  }
}

keys.addEventListener('click', (e) => {
  const btn = e.target.closest('button');
  if (!btn) return;
  const val = btn.dataset.value;
  const action = btn.dataset.action;

  if (action === 'clear') return clearAll();
  if (action === 'back') return backspace();
  if (action === 'equals') return evaluate();
  if (val) return append(val);
});

// Keyboard support
window.addEventListener('keydown', (e) => {
  if (e.key >= '0' && e.key <= '9') append(e.key);
  else if (['+', '-', '*', '/', '%', '.'].includes(e.key)) append(e.key);
  else if (e.key === 'Backspace') backspace();
  else if (e.key === 'Escape') clearAll();
  else if (e.key === 'Enter') evaluate();
});

render();
