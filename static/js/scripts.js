/*!
* Start Bootstrap - Agency v7.0.12 (https://startbootstrap.com/theme/agency)
* Copyright 2013-2023 Start Bootstrap
* Licensed under MIT (https://github.com/StartBootstrap/startbootstrap-agency/blob/master/LICENSE)
*/

window.addEventListener("DOMContentLoaded", () => {
    const navbarShrink = () => {
        const navbarCollapsible = document.body.querySelector("#mainNav");
        if (!navbarCollapsible) {
            return;
        }

        if (window.scrollY === 0) {
            navbarCollapsible.classList.remove("navbar-shrink");
        } else {
            navbarCollapsible.classList.add("navbar-shrink");
        }
    };

    navbarShrink();
    document.addEventListener("scroll", navbarShrink);

    const mainNav = document.body.querySelector("#mainNav");
    if (mainNav) {
        new bootstrap.ScrollSpy(document.body, {
            target: "#mainNav",
            rootMargin: "0px 0px -40%",
        });
    }

    const navbarToggler = document.body.querySelector(".navbar-toggler");
    const responsiveNavItems = [].slice.call(
        document.querySelectorAll("#navbarResponsive .nav-link")
    );

    responsiveNavItems.map((responsiveNavItem) => {
        responsiveNavItem.addEventListener("click", () => {
            if (window.getComputedStyle(navbarToggler).display !== "none") {
                navbarToggler.click();
            }
        });
    });

    initSizeControls();
    initGenerationModule();
    initPortfolioPanoramas();
});

function initSizeControls() {
    const widthInput = document.getElementById("width");
    const heightInput = document.getElementById("height");
    const tip = document.getElementById("size-tip");

    if (!widthInput || !heightInput || !tip) {
        return;
    }

    const MIN_WIDTH = 256;
    const MAX_WIDTH = 4096;
    const MIN_HEIGHT = 256;
    const MAX_HEIGHT = 4096;
    const MIN_PIXELS = 512 * 512;
    const MAX_PIXELS = 2048 * 2048;

    widthInput.value = 1024;
    heightInput.value = 512;

    const checkRange = (w, h) =>
        w >= MIN_WIDTH &&
        w <= MAX_WIDTH &&
        h >= MIN_HEIGHT &&
        h <= MAX_HEIGHT &&
        w * h >= MIN_PIXELS &&
        w * h <= MAX_PIXELS;

    widthInput.addEventListener("input", () => {
        const w = parseInt(widthInput.value, 10);
        if (Number.isNaN(w)) {
            return;
        }

        const h = Math.round(w / 2);
        heightInput.value = h;
        tip.style.display = checkRange(w, h) ? "none" : "block";
    });

    heightInput.addEventListener("input", () => {
        const h = parseInt(heightInput.value, 10);
        if (Number.isNaN(h)) {
            return;
        }

        const w = h * 2;
        widthInput.value = w;
        tip.style.display = checkRange(w, h) ? "none" : "block";
    });
}

function initGenerationModule() {
    const promptInput = document.getElementById("prompt");
    const widthInput = document.getElementById("width");
    const heightInput = document.getElementById("height");
    const modelInput = document.getElementById("model");
    const negativePromptInput = document.getElementById("negativePrompt");
    const seedInput = document.getElementById("seed");
    const promptExtendInput = document.getElementById("promptExtend");
    const watermarkInput = document.getElementById("watermark");
    const generateBtn = document.getElementById("generateBtn");
    const viewLargeBtn = document.getElementById("viewLargeBtn");
    const previewPanoramaBtn = document.getElementById("previewPanoramaBtn");
    const status = document.getElementById("generationStatus");
    const placeholder = document.getElementById("outputPlaceholder");
    const image = document.getElementById("generatedImage");
    const panel = document.getElementById("generationPanoramaPanel");
    const viewerContainer = document.getElementById("generationPanoramaViewer");
    const meta = document.getElementById("generationMeta");

    if (
        !promptInput ||
        !widthInput ||
        !heightInput ||
        !modelInput ||
        !generateBtn ||
        !viewLargeBtn ||
        !previewPanoramaBtn ||
        !status ||
        !placeholder ||
        !image ||
        !panel ||
        !viewerContainer ||
        !meta
    ) {
        return;
    }

    let generatedImageUrl = "";
    let generationViewer = null;
    let panoramaVisible = false;

    const updateStatus = (message, isError = false) => {
        status.textContent = message;
        status.style.color = isError ? "#dc3545" : "#6c757d";
    };

    const destroyGenerationViewer = () => {
        if (generationViewer) {
            generationViewer.destroy();
            generationViewer = null;
        }
    };

    const hidePanoramaPanel = () => {
        panoramaVisible = false;
        panel.hidden = true;
        previewPanoramaBtn.textContent = "全景播放器";
        destroyGenerationViewer();
    };

    const showGeneratedImage = (imageUrl) => {
        generatedImageUrl = imageUrl;
        image.src = imageUrl;
        image.hidden = false;
        placeholder.hidden = true;
        viewLargeBtn.disabled = false;
        previewPanoramaBtn.disabled = false;
        hidePanoramaPanel();
    };

    const extractBase64Image = (payload) => {
        if (!payload) {
            return "";
        }

        if (typeof payload === "string") {
            return payload;
        }

        const candidates = [
            payload.image,
            payload.base64,
            payload.image_base64,
            payload.panorama,
            payload.result,
            payload.data && payload.data.image,
            payload.data && payload.data.base64,
            payload.data && payload.data.image_base64,
        ];

        return candidates.find((item) => typeof item === "string" && item.trim()) || "";
    };

    const normalizeImageUrl = (value, mimeType = "image/png") => {
        const trimmed = value.trim();
        if (!trimmed) {
            return "";
        }

        if (trimmed.startsWith("data:image/")) {
            return trimmed;
        }

        return `data:${mimeType};base64,${trimmed}`;
    };

    const parseBooleanSelect = (input) => {
        if (!input) {
            return undefined;
        }

        return input.value === "true";
    };

    const parseOptionalInt = (input) => {
        if (!input) {
            return undefined;
        }

        const value = input.value.trim();
        if (!value) {
            return undefined;
        }

        const parsed = parseInt(value, 10);
        return Number.isNaN(parsed) ? undefined : parsed;
    };

    const updateMeta = (payload) => {
        if (!payload || typeof payload !== "object") {
            meta.textContent = "";
            return;
        }

        const metadata = payload.metadata || {};
        const parts = [];

        if (metadata.model) {
            parts.push(`模型：${metadata.model}`);
        }

        if (payload.seed !== null && payload.seed !== undefined) {
            parts.push(`Seed：${payload.seed}`);
        }

        if (payload.saved_path) {
            parts.push(`已保存：${payload.saved_path}`);
        }

        meta.textContent = parts.join(" | ");
    };

    const initGenerationViewer = async () => {
        if (!generatedImageUrl) {
            return;
        }

        destroyGenerationViewer();

        try {
            generationViewer = await createPanoramaViewer(viewerContainer, generatedImageUrl);
        } catch (error) {
            console.error("初始化生成结果全景播放器失败:", error);
            updateStatus(`全景播放器初始化失败：${error.message}`, true);
        }
    };

    generateBtn.addEventListener("click", async () => {
        const prompt = promptInput.value.trim();
        const width = parseInt(widthInput.value, 10);
        const height = parseInt(heightInput.value, 10);
        const model = modelInput.value;
        const negativePrompt = negativePromptInput ? negativePromptInput.value.trim() : "";
        const seed = parseOptionalInt(seedInput);
        const promptExtend = parseBooleanSelect(promptExtendInput);
        const watermark = parseBooleanSelect(watermarkInput);

        if (!prompt) {
            updateStatus("请输入房间或场景描述后再生成。", true);
            return;
        }

        if (Number.isNaN(width) || Number.isNaN(height)) {
            updateStatus("请输入有效的宽高尺寸。", true);
            return;
        }

        generateBtn.disabled = true;
        viewLargeBtn.disabled = true;
        previewPanoramaBtn.disabled = true;
        updateStatus("正在调用 Qwen Image API 生成图片，请稍候...");
        meta.textContent = "";
        hidePanoramaPanel();

        try {
            const response = await fetch("/generate", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    prompt,
                    model,
                    negative_prompt: negativePrompt || undefined,
                    width,
                    height,
                    seed,
                    prompt_extend: promptExtend,
                    watermark,
                }),
            });

            if (!response.ok) {
                let detail = `接口返回状态码 ${response.status}`;
                try {
                    const errorPayload = await response.json();
                    detail = errorPayload.detail || detail;
                } catch (parseError) {
                    // Keep fallback detail when error response is not JSON.
                }
                throw new Error(detail);
            }

            const contentType = response.headers.get("content-type") || "";
            const payload = contentType.includes("application/json")
                ? await response.json()
                : await response.text();

            const base64Image = extractBase64Image(payload);
            const imageUrl = normalizeImageUrl(
                base64Image,
                typeof payload === "object" && payload ? payload.mime_type || "image/png" : "image/png"
            );

            if (!imageUrl) {
                throw new Error("未从 /generate 返回结果中解析到 base64 图片数据");
            }

            showGeneratedImage(imageUrl);
            updateMeta(payload);
            updateStatus("生成完成，可查看大图或打开全景播放器预览。");
        } catch (error) {
            console.error("生成全景图失败:", error);
            updateStatus(`生成失败：${error.message}`, true);
            meta.textContent = "";
        } finally {
            generateBtn.disabled = false;
        }
    });

    previewPanoramaBtn.addEventListener("click", async () => {
        if (!generatedImageUrl) {
            return;
        }

        panoramaVisible = !panoramaVisible;
        panel.hidden = !panoramaVisible;

        if (panoramaVisible) {
            previewPanoramaBtn.textContent = "关闭全景播放器";
            await initGenerationViewer();
        } else {
            previewPanoramaBtn.textContent = "全景播放器";
            destroyGenerationViewer();
        }
    });

    viewLargeBtn.addEventListener("click", () => {
        if (!generatedImageUrl) {
            return;
        }

        window.open(generatedImageUrl, "_blank", "noopener,noreferrer");
    });
}

function initPortfolioPanoramas() {
    const modalViewerMap = new Map();
    const portfolioModals = document.querySelectorAll(".portfolio-modal");

    portfolioModals.forEach((modal) => {
        modal.addEventListener("shown.bs.modal", () => {
            const viewerContainers = modal.querySelectorAll(".portfolio-panorama-viewer");

            viewerContainers.forEach((container) => {
                const panoramaSrc = container.dataset.panoramaSrc;
                if (!panoramaSrc) {
                    return;
                }

                const existingViewer = modalViewerMap.get(container.id);
                if (existingViewer) {
                    existingViewer.destroy();
                }

                createPanoramaViewer(container, panoramaSrc)
                    .then((viewer) => {
                        const currentViewer = modalViewerMap.get(container.id);
                        if (currentViewer) {
                            currentViewer.destroy();
                        }

                        modalViewerMap.set(container.id, viewer);
                    })
                    .catch((error) => {
                        console.error("初始化示例全景播放器失败:", error);
                    });
            });
        });

        modal.addEventListener("hidden.bs.modal", () => {
            const viewerContainers = modal.querySelectorAll(".portfolio-panorama-viewer");

            viewerContainers.forEach((container) => {
                const viewer = modalViewerMap.get(container.id);
                if (viewer) {
                    viewer.destroy();
                    modalViewerMap.delete(container.id);
                }
            });
        });
    });
}

async function createPanoramaViewer(container, panoramaSource) {
    const resolvedPanoramaSource = await preparePanoramaSource(panoramaSource);

    return pannellum.viewer(container, {
        type: "equirectangular",
        panorama: resolvedPanoramaSource,
        autoLoad: true,
        showControls: true,
        compass: false,
        draggable: true,
        mouseZoom: true,
        backgroundColor: [17, 17, 17],
        hfov: 110,
        pitch: 0,
        yaw: 0,
    });
}

async function preparePanoramaSource(source) {
    if (!source || source.startsWith("data:image/")) {
        return source;
    }

    if (window.location.protocol === "file:") {
        throw new Error("当前页面是以 file:// 方式打开的，真正的全景视角需要通过本地 HTTP 服务访问页面。");
    }

    const absoluteSource = new URL(source, window.location.href).href;
    return absoluteSource;
}

function loadImageAsDataUrl(source) {
    return new Promise((resolve, reject) => {
        const image = new Image();

        image.onload = () => {
            try {
                const canvas = document.createElement("canvas");
                canvas.width = image.naturalWidth;
                canvas.height = image.naturalHeight;

                const context = canvas.getContext("2d");
                if (!context) {
                    reject(new Error("无法创建画布上下文"));
                    return;
                }

                context.drawImage(image, 0, 0);
                resolve(canvas.toDataURL("image/jpeg"));
            } catch (error) {
                reject(error);
            }
        };

        image.onerror = () => {
            reject(new Error(`无法读取图片资源: ${source}`));
        };

        image.src = source;
    });
}
