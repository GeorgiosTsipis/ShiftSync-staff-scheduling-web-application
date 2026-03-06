// ── Modal logic ───────────────────────────────────────────────────────────
const overlay = document.getElementById('modalOverlay');
const modalTitle = document.getElementById('modalTitle');
const modalSub   = document.getElementById('modalSub');
const fStaff     = document.getElementById('fStaff');
const fDay       = document.getElementById('fDay');
const fShift     = document.getElementById('fShift');
const fWeek      = document.getElementById('fWeek');
const fNote      = document.getElementById('fNote');

function openModal(day, shiftType, weekStart) {
  fDay.value   = day;
  fShift.value = shiftType;
  fWeek.value  = weekStart;
  if (fNote) fNote.value = '';
  modalTitle.textContent = `Assign Staff`;
  modalSub.textContent   = `${day} · ${shiftType} shift`;
  overlay.classList.add('open');
}

function closeModal() {
  overlay.classList.remove('open');
}

// Close on overlay click
overlay?.addEventListener('click', e => {
  if (e.target === overlay) closeModal();
});

// Close on Escape
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeModal();
});

// ── Staff page modal ──────────────────────────────────────────────────────
const staffOverlay = document.getElementById('staffModalOverlay');
const editOverlay  = document.getElementById('editModalOverlay');

function openAddStaff() {
  staffOverlay?.classList.add('open');
}
function closeAddStaff() {
  staffOverlay?.classList.remove('open');
}

function openEditStaff(id, name, role, phone, email) {
  document.getElementById('eId').value    = id;
  document.getElementById('eName').value  = name;
  document.getElementById('eRole').value  = role;
  document.getElementById('ePhone').value = phone;
  document.getElementById('eEmail').value = email;
  editOverlay?.classList.add('open');
}
function closeEditStaff() {
  editOverlay?.classList.remove('open');
}

staffOverlay?.addEventListener('click', e => { if (e.target === staffOverlay) closeAddStaff(); });
editOverlay?.addEventListener('click',  e => { if (e.target === editOverlay)  closeEditStaff(); });