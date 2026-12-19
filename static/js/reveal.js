// Show/hide a panel from a button (e.g. JWatt "⚙ Settings").
// The button keeps aria-expanded in step so screen readers know the state.
function toggleReveal(btn, panelId) {
  var panel = document.getElementById(panelId);
  if (!panel) return;
  var nowHidden = panel.classList.toggle('hidden');
  if (btn) btn.setAttribute('aria-expanded', nowHidden ? 'false' : 'true');
}
