document.addEventListener('DOMContentLoaded', () => {
    const inputText = document.getElementById('input-text');
    const targetLang = document.getElementById('target-lang');
    const translateBtn = document.getElementById('translate-btn');
    const translatedText = document.getElementById('translated-text');
    const errorMsg = document.getElementById('error');

    // Show error message
    function showError(message) {
        errorMsg.textContent = message;
        errorMsg.classList.remove('hidden');
        setTimeout(() => {
            errorMsg.classList.add('hidden');
            errorMsg.textContent = '';
        }, 5000);
    }

    // Handle translation
    async function translate() {
        const text = inputText.value.trim();
        const lang = targetLang.value;

        if (!text) {
            showError('Please enter text to translate');
            return;
        }
        if (!lang) {
            showError('Please select a target language');
            return;
        }

        // Show loading state
        translatedText.value = 'Translating...';

        try {
            const response = await fetch('/translate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text, target_lang: lang })
            });
            const data = await response.json();
            if (!response.ok) throw new Error(data.error || 'Translation failed');
            translatedText.value = data.translated_text || '';
            errorMsg.classList.add('hidden');
        } catch (error) {
            showError('Translation error: ' + error.message);
            translatedText.value = '';
            console.error('Translation failed:', error);
        }
    }

    // Event listeners
    translateBtn.addEventListener('click', translate);
    inputText.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            translate();
        }
    });
});

function translateText() {
    const inputText = document.getElementById('input-text');
    const targetLang = document.getElementById('target-lang');
    const resultDiv = document.getElementById('result');

    const text = inputText.value.trim();
    const lang = targetLang.value;

    if (!text) {
        showError('Please enter text to translate');
        return;
    }

    // Show loading state
    resultDiv.innerHTML = 'Translating...';

    fetch('/translate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            text: text,
            target_lang: lang
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            showError(data.error);
        } else {
            resultDiv.innerHTML = data.translated_text;
        }
    })
    .catch(error => {
        showError('Translation failed: ' + error.message);
    });
}

function showError(message) {
    const resultDiv = document.getElementById('result');
    resultDiv.innerHTML = `<div class="error">${message}</div>`;
}

