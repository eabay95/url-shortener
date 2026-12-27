const form = document.getElementById("shorten-form");
const urlInput = document.getElementById("url-input");
const urlList = document.getElementById("url-list");
const message = document.getElementById("message");

function showMessage(text, error = false) {
    message.textContent = text;
    message.className = error ? "error" : "success";
}

async function apiRequest(path, options = {}) {
    const response = await fetch(path, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}

async function loadUrls() {
    try {
        const urls = await apiRequest("/api/urls");

        document.getElementById("total-links").textContent =
            urls.length;

        document.getElementById("total-clicks").textContent =
            urls.reduce((total, url) => total + url.clicks, 0);

        urlList.replaceChildren();

        if (urls.length === 0) {
            const empty = document.createElement("p");
            empty.textContent = "No shortened URLs yet.";
            urlList.appendChild(empty);
            return;
        }

        urls.forEach(renderUrl);

    } catch (error) {
        showMessage(error.message, true);
    }
}

function renderUrl(url) {
    const item = document.createElement("div");
    item.className = "url-item";

    const link = document.createElement("a");
    link.href = url.short_url;
    link.textContent = url.short_url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";

    const original = document.createElement("p");
    original.className = "original-url";
    original.textContent = url.original_url;

    const actions = document.createElement("div");
    actions.className = "actions";

    const copyButton = document.createElement("button");
    copyButton.textContent = "Copy";
    copyButton.className = "secondary";

    copyButton.onclick = async () => {
        try {
            await navigator.clipboard.writeText(url.short_url);
            showMessage("Link copied!");
        } catch {
            showMessage("Unable to copy link.", true);
        }
    };

    const deleteButton = document.createElement("button");
    deleteButton.textContent = "Delete";
    deleteButton.className = "danger";

    deleteButton.onclick = () => deleteUrl(url.short_code);

    const clicks = document.createElement("span");
    clicks.textContent = `${url.clicks} clicks`;

    actions.append(copyButton, deleteButton, clicks);
    item.append(link, original, actions);
    urlList.appendChild(item);
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    try {
        await apiRequest("/api/urls", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                url: urlInput.value.trim()
            })
        });

        form.reset();
        showMessage("Short URL created successfully!");
        await loadUrls();

    } catch (error) {
        showMessage(error.message, true);
    }
});

async function deleteUrl(shortCode) {
    if (!confirm("Delete this shortened URL?")) {
        return;
    }

    try {
        await apiRequest(
            `/api/urls/${encodeURIComponent(shortCode)}`,
            { method: "DELETE" }
        );

        showMessage("URL deleted successfully!");
        await loadUrls();

    } catch (error) {
        showMessage(error.message, true);
    }
}

document.getElementById("refresh-btn")
    .addEventListener("click", loadUrls);

loadUrls();