'use strict';

// Each playlist owns its player. Pages without playlists need no setup.
document.querySelectorAll('[data-episode-player]').forEach((playlist) => {
    const audio = playlist.querySelector('audio');
    const status = playlist.querySelector('[data-status]');
    const buttons = playlist.querySelectorAll('[data-episode-src]');
    let selected = null;
    if (!audio || !status) return;

    const title = () => selected ? selected.textContent.trim() : '';
    audio.addEventListener('play', () => { status.textContent = `Playing: ${title()}`; });
    audio.addEventListener('pause', () => { status.textContent = `Paused: ${title()}`; });
    audio.addEventListener('ended', () => { status.textContent = `Finished: ${title()}`; });
    audio.addEventListener('error', () => { status.textContent = `Unable to load: ${title()}`; });

    buttons.forEach((button) => {
        button.addEventListener('click', () => {
            selected = button;
            buttons.forEach((item) => {
                const active = item === button;
                item.setAttribute('aria-pressed', String(active));
                item.closest('tr').classList.toggle('table-active', active);
            });
            audio.src = button.dataset.episodeSrc;
            status.textContent = `Loading: ${title()}`;
            const playback = audio.play();
            if (playback) playback.catch(() => {
                status.textContent = `Unable to play: ${title()}. Try the audio controls.`;
            });
        });
    });
});
