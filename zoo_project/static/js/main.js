/* ─── main.js ─────────────────────────────────────────────── */
'use strict';

// ── Phone number formatting ──────────────────────────────────
document.querySelectorAll('input[placeholder*="+375"]').forEach(input => {
  input.addEventListener('input', () => {
    let v = input.value.replace(/\D/g, '');
    if (v.startsWith('375')) v = v.slice(3);
    let result = '+375 ';
    if (v.length > 0) result += '(' + v.slice(0, 2);
    if (v.length >= 2) result += ') ' + v.slice(2, 5);
    if (v.length >= 5) result += '-' + v.slice(5, 7);
    if (v.length >= 7) result += '-' + v.slice(7, 9);
    input.value = result;
  });
});

// ── Client-side form validation ──────────────────────────────
// КЛИЕНТСКАЯ ВАЛИДАЦИЯ: Bootstrap-проверка форм на стороне браузера
// (checkValidity) — срабатывает на формах с атрибутом novalidate.
(function() {
  const forms = document.querySelectorAll('form[novalidate]');
  forms.forEach(form => {
    form.addEventListener('submit', event => {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add('was-validated');
    }, false);
  });
})();

// ── Ticket price calculator ──────────────────────────────────
(function() {
  const typeSelect   = document.getElementById('id_ticket_type');
  const dateInput    = document.getElementById('id_visit_date');
  const qtyInput     = document.getElementById('id_quantity');
  const promoInput   = document.getElementById('id_promo_code');
  const calcDiv      = document.getElementById('priceCalc');
  const totalSpan    = document.getElementById('totalPrice');
  if (!typeSelect || !calcDiv) return;

  // Prices injected from template or fetched; fallback map
  const prices = {};  // filled by server if needed

  function recalc() {
    const qty = parseInt(qtyInput?.value) || 1;
    const opt = typeSelect.selectedOptions[0];
    if (!opt) return;
    const dateVal = dateInput?.value;
    let isWeekend = false;
    if (dateVal) {
      const d = new Date(dateVal);
      isWeekend = (d.getDay() === 0 || d.getDay() === 6);
    }
    const wd = parseFloat(opt.dataset.weekday || 0);
    const we = parseFloat(opt.dataset.weekend || 0);
    const unit = isWeekend ? we : wd;
    if (!unit) return;
    const total = (unit * qty).toFixed(2);
    totalSpan.textContent = total + ' BYN';
    calcDiv.style.display = 'block';
  }

  [typeSelect, dateInput, qtyInput].forEach(el => {
    if (el) el.addEventListener('change', recalc);
  });
})();

// ── Auto-dismiss messages after 5s ──────────────────────────
setTimeout(() => {
  document.querySelectorAll('.alert.alert-dismissible').forEach(el => {
    if (window.bootstrap) {
      const a = window.bootstrap.Alert.getOrCreateInstance(el);
      a.close();
    }
  });
}, 5000);
