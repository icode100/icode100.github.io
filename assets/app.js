(() => {
    const query = selector => document.querySelector(selector);
    const download = query('[data-dmg-repo]');
    const repo = new URL(download.dataset.dmgRepo).pathname;
    const starCount = query('#stars');
    async function updateStars() {
        try {
            const response = await fetch(`https://api.github.com/repos${repo}`, { signal: AbortSignal.timeout(5000) });
            if (!response.ok) return;
            const { stargazers_count: stars } = await response.json();
            if (Number.isSafeInteger(stars)) starCount.textContent = stars.toLocaleString();
        } catch {
            // Keep the published count if the repository API is offline.
        }
    }
    updateStars();
    window.bindAppDownloads?.(document, (release, dmg) => {
        query('#version').textContent = release.tag_name.replace(/^v/, '');
        const mb = dmg.size / 1000000;
        query('#size').textContent = mb < 1 ? Math.round(dmg.size / 1000) + ' KB' : Number(mb.toFixed(1)) + ' MB';
        query('#date').textContent = new Date(dmg.created_at).toLocaleDateString('en-GB', {
            day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'
        });
    });

    const strip = query('.shots');
    const shots = Array.from(strip.querySelectorAll('.shot'));
    const controls = query('.controls');
    const previous = controls.querySelector('.prev');
    const next = controls.querySelector('.next');
    function updateArrows() {
        const end = strip.scrollWidth - strip.clientWidth;
        controls.hidden = end < 2;
        previous.disabled = strip.scrollLeft < 2;
        next.disabled = strip.scrollLeft > end - 2;
    }
    function move(direction) {
        const step = shots[1].offsetLeft - shots[0].offsetLeft;
        strip.scrollBy({
            left: step * direction,
            behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'
        });
    }
    previous.addEventListener('click', () => move(-1));
    next.addEventListener('click', () => move(1));
    strip.addEventListener('scroll', updateArrows);
    new ResizeObserver(updateArrows).observe(strip);
    updateArrows();

    const dialog = query('dialog');
    const image = dialog.querySelector('img');
    let current = 0;
    function display(index) {
        current = (index + shots.length) % shots.length;
        const shot = shots[current];
        image.src = shot.href;
        image.alt = shot.querySelector('img').alt;
        dialog.querySelector('p').textContent = `${current + 1} / ${shots.length} · ${shot.querySelector('.shot-title').textContent}`;
    }
    shots.forEach((shot, index) => {
        shot.addEventListener('click', event => {
            if (!dialog.showModal || event.metaKey || event.ctrlKey || event.shiftKey) return;
            event.preventDefault();
            display(index);
            dialog.showModal();
        });
    });
    dialog.querySelector('.prev').addEventListener('click', () => display(current - 1));
    dialog.querySelector('.next').addEventListener('click', () => display(current + 1));
    dialog.querySelector('.close').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {
        if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener('keydown', event => {
        if (event.key === 'ArrowRight') display(current + 1);
        if (event.key === 'ArrowLeft') display(current - 1);
    });

    const share = query('.share');
    if (navigator.clipboard?.writeText) {
        share.hidden = false;
        const label = share.querySelector('span');
        share.addEventListener('click', async () => {
            try {
                await navigator.clipboard.writeText(query('link[rel=canonical]').href);
                label.textContent = 'Link copied';
            } catch {
                label.textContent = 'Copy the address from your browser';
            }
            setTimeout(() => { label.textContent = 'Copy page link'; }, 2500);
        });
    }
})();
