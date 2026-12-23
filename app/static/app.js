const urlInput = document.getElementById('urlInput');
const scrapeBtn = document.getElementById('scrapeBtn');
const downloadBtn = document.getElementById('downloadBtn');
const errorMsg = document.getElementById('errorMsg');
const errorText = document.getElementById('errorText');
const previewSection = document.getElementById('previewSection');
const markdownPreview = document.getElementById('markdownPreview');
const loadingSpinner = document.getElementById('loadingSpinner');

const csrfToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

let currentMarkdown = '';
let currentUrl = '';

// Enter-Taste im Input
urlInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') scrapeBtn.click();
});

// Scrape Button
scrapeBtn.addEventListener('click', async () => {
    const url = urlInput.value.trim();

    if (!url) {
        showError('Bitte URL eingeben');
        return;
    }

    // Tastaturfokus geht beim Sperren des Knopfs verloren und wird danach zurückgegeben
    const hadFocus = document.activeElement === scrapeBtn;

    // UI Reset
    hideError();
    previewSection.classList.add('wn-hidden');
    loadingSpinner.classList.remove('wn-hidden');
    scrapeBtn.disabled = true;

    try {
        const response = await fetch('/scrape', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({ url })
        });

        // Fehlerseiten (500, abgelaufene Sitzung, Anmeldung) sind kein JSON
        const data = await response.json().catch(() => ({}));

        if (!response.ok || typeof data.markdown !== 'string') {
            throw new Error(data.message || data.error || 'Fehler beim Scraping');
        }

        currentMarkdown = data.markdown;
        currentUrl = data.url;

        markdownPreview.textContent = currentMarkdown;
        previewSection.classList.remove('wn-hidden');

    } catch (error) {
        // TypeError: keine Verbindung; die englische Browsermeldung nicht zeigen
        showError(error instanceof TypeError ? 'Fehler beim Scraping' : error.message);
    } finally {
        loadingSpinner.classList.add('wn-hidden');
        scrapeBtn.disabled = false;
        if (hadFocus && document.activeElement === document.body) scrapeBtn.focus({ preventScroll: true });
    }
});

// Download Button
downloadBtn.addEventListener('click', async () => {
    hideError();
    try {
        const response = await fetch('/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({
                markdown: currentMarkdown,
                url: currentUrl
            })
        });

        // Sonst landet die Fehlerantwort als .md-Datei auf der Platte
        if (!response.ok || !response.headers.get('content-type')?.startsWith('text/markdown')) {
            throw new Error();
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        // Bei Umlauten folgt auf filename= noch ein filename*=, das nicht in den Namen gehört
        a.download = response.headers.get('content-disposition')?.split('filename=')[1]?.split(';')[0].replace(/"/g, '') || 'output.md';
        a.click();

    } catch (error) {
        showError('Download fehlgeschlagen');
    }
});

function showError(message) {
    errorText.textContent = message;
    errorMsg.classList.remove('wn-hidden');
}

function hideError() {
    errorMsg.classList.add('wn-hidden');
}
