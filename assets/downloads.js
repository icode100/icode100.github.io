// Keep each anchor's direct DMG URL as the fallback if the GitHub API is unavailable.
window.bindAppDownloads = function (container, onRelease) {
    container.querySelectorAll('[data-dmg-repo]').forEach(link => {
        const ready = resolveLatestDmg(link, onRelease);
        async function waitForDmg(event) {
            event.preventDefault();
            await ready;
            window.location.assign(link.href);
        }
        link.addEventListener('click', waitForDmg);
        ready.then(() => link.removeEventListener('click', waitForDmg));
    });
};

async function resolveLatestDmg(link, onRelease) {
    const repo = link.dataset.dmgRepo;
    try {
        const response = await fetch(`https://api.github.com/repos${new URL(repo).pathname}/releases/latest`, {
            signal: AbortSignal.timeout(5000)
        });
        if (!response.ok) return;
        const release = await response.json();
        const suffix = `-${link.dataset.dmgArch}.dmg`;
        const base = `${repo}/releases/download/${release.tag_name}/`;
        // A single release can contain more than one build of the same app.
        const build = asset => Number(asset.name.match(/-build(\d+)-/i)?.[1] ?? 0);
        const [dmg] = release.assets
            .filter(asset => asset.state === 'uploaded' && asset.name.endsWith(suffix) &&
                asset.browser_download_url === base + asset.name)
            .sort((a, b) => build(b) - build(a) || Date.parse(b.created_at) - Date.parse(a.created_at));
        if (dmg) {
            link.href = dmg.browser_download_url;
            onRelease?.(release, dmg);
        }
    } catch {
        // Leave the working fallback in place on timeout, rate limiting or network failure.
    }
}
