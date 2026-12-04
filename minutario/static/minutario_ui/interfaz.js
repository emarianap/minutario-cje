(() => {
  'use strict';
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const feedback = $('#copy-feedback');
  const motionOK = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Una sola lista de opciones abierta; Escape y clic fuera también la cierran.
  $$('.menu').forEach(menu => menu.addEventListener('toggle', () => {
    if (menu.open) $$('.menu').forEach(other => { if (other !== menu) other.open = false; });
  }));
  document.addEventListener('click', event => $$('.menu[open]').forEach(menu => {
    if (!menu.contains(event.target)) menu.open = false;
  }));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') $$('.menu[open]').forEach(menu => { menu.open = false; $('summary', menu)?.focus(); });
  });

  async function copyText(value, button) {
    let copied = false;
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(value); copied = true;
      }
    } catch (_) { /* Probar también el método compatible con HTTP interno. */ }
    if (!copied) {
      const input = document.createElement('textarea');
      input.value = value;
      input.setAttribute('readonly', '');
      Object.assign(input.style, {position:'fixed', opacity:'0', left:'0', top:'0', width:'1px', height:'1px'});
      // Mantener el campo temporal dentro del diálogo modal, fuera del área inerte.
      (button.closest('dialog') || document.body).append(input);
      try { input.focus(); input.select(); input.setSelectionRange(0, value.length); copied = document.execCommand('copy'); }
      catch (_) { copied = false; }
      input.remove(); button.focus();
    }
    if (copied) {
      const label = $('[data-copy-label]', button);
      if (label) {
        const original = label.dataset.original || label.textContent;
        label.dataset.original = original;
        label.textContent = 'Copiado';
        clearTimeout(button._copyTimer);
        button._copyTimer = setTimeout(() => { label.textContent = original; }, 1800);
      }
      if (feedback) feedback.textContent = 'Número copiado: ' + value;
    } else {
      if (feedback) feedback.textContent = 'No se pudo copiar. Selecciona el folio y cópialo manualmente.';
      const dialog = button.closest('dialog');
      if (dialog && !$('.copy-error', dialog)) {
        const message = document.createElement('p'); message.className = 'copy-error';
        message.textContent = 'Selecciona el número para copiarlo manualmente.'; dialog.append(message);
      }
    }
  }
  $$('[data-copy]').forEach(button => button.addEventListener('click', () => copyText(button.dataset.copy, button)));

  $$('[data-password-target]').forEach(button => button.addEventListener('click', () => {
    const input = document.getElementById(button.dataset.passwordTarget);
    const reveal = input.type === 'password'; input.type = reveal ? 'text' : 'password';
    button.setAttribute('aria-pressed', String(reveal));
    button.setAttribute('aria-label', reveal ? 'Ocultar contraseña' : 'Mostrar contraseña');
  }));

  $$('[data-counter]').forEach(input => {
    const output = document.getElementById(input.dataset.counter);
    const update = () => { if (output) output.textContent = Array.from(input.value).length + '/' + input.maxLength; };
    input.addEventListener('input', update); update();
  });

  function openDialog(dialog) {
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
  }
  function closeDialog(dialog) {
    if (typeof dialog.close === 'function') dialog.close();
    else dialog.removeAttribute('open');
  }
  $$('[data-close-dialog]').forEach(button => button.addEventListener('click', () => closeDialog(button.closest('dialog'))));
  $$('[data-open-dialog]').forEach(dialog => {
    openDialog(dialog);
    dialog.addEventListener('close', () => {
      const row = document.getElementById(dialog.dataset.highlight || '');
      if (row) {
        row.scrollIntoView({behavior:motionOK ? 'smooth' : 'auto', block:'center'});
        $('a', row)?.focus({preventScroll:true});
      }
    });
  });

  let pendingForm = null;
  const confirmDialog = $('#confirm-dialog');
  $('#confirm-submit')?.addEventListener('click', () => {
    const form = pendingForm; pendingForm = null; closeDialog(confirmDialog);
    if (form) { form.dataset.confirmed = 'yes'; form.requestSubmit(); }
  });
  confirmDialog?.addEventListener('close', () => { pendingForm = null; });

  let dirty = false, submitting = false;
  $$('[data-unsaved-form]').forEach(form => {
    form.addEventListener('input', () => { dirty = true; });
    form.addEventListener('change', () => { dirty = true; });
  });
  window.addEventListener('beforeunload', event => {
    if (dirty && !submitting) { event.preventDefault(); event.returnValue = ''; }
  });
  $$('form').forEach(form => form.addEventListener('submit', event => {
    if (!form.checkValidity()) { event.preventDefault(); form.reportValidity(); return; }
    if (form.dataset.confirm && form.dataset.confirmed !== 'yes') {
      event.preventDefault();
      if (typeof confirmDialog?.showModal === 'function') {
        pendingForm = form; $('#confirm-text').textContent = form.dataset.confirm; openDialog(confirmDialog);
      } else if (window.confirm(form.dataset.confirm)) {
        form.dataset.confirmed = 'yes'; form.requestSubmit();
      }
      return;
    }
    if (form.dataset.submitting === 'yes') { event.preventDefault(); return; }
    // Impedir envíos repetidos únicamente en formularios POST.
    if (form.method.toLowerCase() === 'post') {
      form.dataset.submitting = 'yes'; submitting = true;
      form.setAttribute('aria-busy', 'true');
      const button = $('button[type="submit"]', form);
      if (button) {
        button.dataset.originalHtml = button.innerHTML;
        button.disabled = true;
        if (button.dataset.busyLabel) button.textContent = button.dataset.busyLabel;
      }
    }
  }));
  window.addEventListener('pageshow', () => {
    submitting = false;
    $$('form[data-submitting]').forEach(form => { delete form.dataset.submitting; form.removeAttribute('aria-busy'); });
    $$('button[data-original-html]').forEach(button => { button.disabled = false; button.innerHTML = button.dataset.originalHtml; delete button.dataset.originalHtml; });
  });
})();

// El inicio siempre debe corresponder a un minutario permitido.
(() => {
  const form = document.querySelector('[data-user-access-form]');
  if (!form) return;
  const select = form.querySelector('[name="minutario_inicio"]');
  const checks = [...form.querySelectorAll('[name="minutarios"]')];
  const help = document.getElementById('default-help');
  const sync = () => {
    const allowed = new Set(checks.filter(input => input.checked).map(input => input.value));
    for (const option of select.options) option.disabled = !!option.value && !allowed.has(option.value);
    if (select.value && !allowed.has(select.value)) {
      select.value = '';
      if (help) help.textContent = 'Elige el minutario de inicio entre los accesos marcados.';
    } else if (help) help.textContent = 'Se abrirá automáticamente al iniciar sesión.';
  };
  checks.forEach(input => input.addEventListener('change', sync));
  sync();
})();
