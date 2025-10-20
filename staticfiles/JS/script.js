// ==============================
// A) WIZARD (SIMULACIÓN DE AVANCE)
// ==============================
document.addEventListener("DOMContentLoaded", () => {
  const form    = document.getElementById("wizardForm");
  const step1   = document.getElementById("step-1");
  const step2   = document.getElementById("step-2");
  const toStep2 = document.getElementById("toStep2");
  const backTo1 = document.getElementById("backTo1");
  const steps   = document.querySelectorAll(".stepper .step");

  // Si no estamos en la pantalla del wizard, salimos
  if (!form || !step1 || !step2 || !toStep2 || !backTo1 || steps.length < 2) return;

  function goTo(stepNumber){
    if (stepNumber === 1){
      step2.classList.add("d-none");
      step1.classList.remove("d-none");
      steps[1].classList.remove("active");
      steps[0].classList.remove("done");
      steps[0].classList.add("active");
    } else if (stepNumber === 2){
      step1.classList.add("d-none");
      step2.classList.remove("d-none");
      steps[0].classList.remove("active");
      steps[0].classList.add("done");
      steps[1].classList.add("active");
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // Avanzar SIEMPRE al paso 2 (simulación, sin validar)
  toStep2.addEventListener("click", () => {
    // -- Para volver a validar más adelante, descomenta:
    // if (!form.checkValidity()) {
    //   form.classList.add("was-validated");
    //   const firstInvalid = form.querySelector(':invalid');
    //   firstInvalid?.focus();
    //   return;
    // }
    goTo(2);
  });

  // Volver a paso 1
  backTo1.addEventListener("click", () => goTo(1));

  // (Opcional) Avanzar con Enter estando en Paso 1
  form.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !step1.classList.contains("d-none")) {
      e.preventDefault();
      goTo(2);
    }
  });

  // Toggle del Monto (checkbox + input)
  const toggleMonto = document.getElementById('checkMonto');
  const montoInput  = document.getElementById('montoInput');
  if (toggleMonto && montoInput) {
    const updateMonto = () => {
      const on = toggleMonto.checked;
      montoInput.disabled = !on;
      montoInput.required = on; // por ahora no validamos, pero queda listo
      if (!on) montoInput.value = '';
    };
    toggleMonto.addEventListener('change', updateMonto);
    updateMonto();
  }
});


// =======================================
// B) CLICK EN FILAS Y OFFCANVAS (SEPARADO)
// =======================================

// Si las filas existen al cargar, enlazamos
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll('.clickable-row').forEach(row => {
    row.addEventListener('click', onRowClick);
  });
});

// Si agregas filas dinámicamente, usa delegación (descomenta esto y comenta el bloque de arriba)
// document.addEventListener('click', (e) => {
//   const row = e.target.closest('.clickable-row');
//   if (!row) return;
//   onRowClick.call(row, e);
// });

function onRowClick(event) {
  // this = <tr class="clickable-row"> con <td>...
  const tds = this.cells;
  if (!tds || tds.length === 0) return;

  const customerId           = (tds[0]?.textContent || '').trim();
  const customerSurnames     = (tds[2]?.textContent || '').trim();
  const customerEnrollStatus = (tds[3]?.textContent || '').trim();
  const customerDateRegister = (tds[4]?.textContent || '').trim();
  const customerBranch       = (tds[5]?.textContent || '').trim();
  const customerStatus       = (tds[6]?.textContent || '').trim();

  // Rellenar contenido del offcanvas
  const body = document.querySelector('.offcanvas-body');
  if (body) {
    body.innerHTML = `
      <div class="card shadow-sm border-0 rounded-4 mb-3">
        <div class="card-body">
          <div class="d-flex flex-wrap align-items-center gap-3">
            <div class="me-auto">
              <div class="text-uppercase text-muted small mb-1">Folio</div>
              <h3 class="mb-0 fw-bold lh-1">${customerId || '000000FOLIO'}</h3>
            </div>
            <div class="d-flex flex-column align-items-start">
              <span class="badge px-3 py-2 rounded-pill bg-success-subtle text-success-emphasis fw-semibold mb-2">
                Estatus: ${customerEnrollStatus || 'SENTENCIA'}
              </span>
              <span class="badge px-3 py-2 rounded-pill bg-primary-subtle text-primary-emphasis fw-semibold">
                Proceso: ${customerStatus || 'CONCLUIDO'}
              </span>
            </div>
          </div>
          <div class="mt-3 text-muted small">
            <span class="me-2">Materia:</span>
            <span class="badge bg-dark-subtle text-dark-emphasis px-3 py-2">${customerBranch || 'LABORAL'}</span>
          </div>
        </div>
      </div>

      <div class="card border-0 rounded-4 shadow-sm mb-3">
        <div class="card-header bg-body border-0 pb-0">
          <h6 class="mb-3 text-uppercase text-muted">Detalles</h6>
        </div>
        <div class="card-body pt-0">
          <div class="list-group list-group-flush">
            <div class="list-group-item px-0 d-flex">
              <div class="col-5 text-uppercase text-muted small">Caso</div>
              <div class="col-7 fw-medium">${customerSurnames || 'CASO...'}</div>
            </div>
            <div class="list-group-item px-0 d-flex">
              <div class="col-5 text-uppercase text-muted small">Fecha de inicio</div>
              <div class="col-7 fw-medium">${customerDateRegister || '00/00/0000'}</div>
            </div>
            <div class="list-group-item px-0 d-flex">
              <div class="col-5 text-uppercase text-muted small">Monto</div>
              <div class="col-7 fw-medium">$ 00.00</div>
            </div>
          </div>
        </div>
      </div>

      <div class="card border-0 rounded-4 shadow-sm">
        <div class="card-header bg-body border-0 pb-0">
          <h6 class="mb-3 text-uppercase text-muted">Descripción</h6>
        </div>
        <div class="card-body pt-0">
          <p class="mb-0 text-secondary">
            Lorem ipsum dolor sit amet, consectetur adipiscing elit...
          </p>
        </div>
      </div>
    `;
  }

  // Abrir el offcanvas (requiere bootstrap.bundle.js)
  const offcanvasElement = document.getElementById('offcanvasRight');
  if (offcanvasElement) {
    const bsOffcanvas = bootstrap.Offcanvas.getOrCreateInstance(offcanvasElement);
    bsOffcanvas.show();
  }
}
