'use strict';
for (const [name, colour] of Object.entries(qm.colours)) document.documentElement.style.setProperty(name, colour);
const wanted = new URLSearchParams(location.search).get('at');
document.getElementById('at').textContent = wanted;
document.getElementById('home').addEventListener('click', () => location.assign(qm.home));
document.getElementById('again').addEventListener('click', () => location.replace(wanted));
document.getElementById('home').focus();
