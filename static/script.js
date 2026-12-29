(() => {
    const menuToggle = document.querySelector(".menu-toggle");
    const siteNavigation = document.querySelector("#site-navigation");

    if (menuToggle && siteNavigation) {
        function closeMenu() {
            menuToggle.setAttribute("aria-expanded", "false");
            siteNavigation.classList.remove("is-open");
        }

        menuToggle.addEventListener("click", () => {
            const isExpanded = menuToggle.getAttribute("aria-expanded") === "true";
            if (!isExpanded) {
                closePopovers();
            }
            menuToggle.setAttribute("aria-expanded", String(!isExpanded));
            siteNavigation.classList.toggle("is-open", !isExpanded);
        });

        siteNavigation.addEventListener("click", (event) => {
            if (
                event.target.closest("a") &&
                window.matchMedia("(max-width: 760px)").matches
            ) {
                closeMenu();
            }
        });

        document.addEventListener("keydown", (event) => {
            if (
                event.key === "Escape" &&
                menuToggle.getAttribute("aria-expanded") === "true"
            ) {
                closeMenu();
                menuToggle.focus();
            }
        });
    }

    const navUtilities = document.querySelector(".nav-utilities");
    const popoverToggles = Array.from(
        document.querySelectorAll(".nav-utility-icon[aria-controls]")
    );
    const searchToggle = document.querySelector(".search-toggle");
    const navSearchInput = document.querySelector("#nav-content-search");
    const navSearchResults = document.querySelector("#nav-search-results");
    let searchItems = null;
    let searchItemsPromise = null;
    let isLoadingSearchItems = false;
    let lastOpenToggle = null;

    function closePopovers(returnFocus = false) {
        for (const toggle of popoverToggles) {
            const popover = document.getElementById(
                toggle.getAttribute("aria-controls")
            );
            if (popover) {
                popover.hidden = true;
            }
            toggle.setAttribute("aria-expanded", "false");
        }

        if (returnFocus && lastOpenToggle) {
            lastOpenToggle.focus();
        }
        lastOpenToggle = null;
    }

    function showSearchMessage(message, className = "nav-search-hint") {
        if (!navSearchResults) {
            return;
        }
        const paragraph = document.createElement("p");
        paragraph.className = className;
        paragraph.textContent = message;
        navSearchResults.replaceChildren(paragraph);
    }

    function loadSearchItems() {
        if (!searchItemsPromise) {
            searchItemsPromise = (async () => {
                const response = await fetch(
                    searchToggle?.dataset.apiUrl || "/api/icerikler",
                    { headers: { Accept: "application/json" } }
                );
                if (!response.ok) {
                    throw new Error(
                        `İçerik isteği başarısız oldu (${response.status}).`
                    );
                }

                const contents = await response.json();
                if (
                    !Array.isArray(contents) ||
                    contents.some((item) =>
                        !Number.isInteger(item?.id) ||
                        typeof item.title !== "string" ||
                        typeof item.description !== "string" ||
                        typeof item.info !== "string"
                    )
                ) {
                    throw new Error("Arama için geçerli bir içerik listesi alınamadı.");
                }
                return contents;
            })();
        }

        return searchItemsPromise.catch((error) => {
            searchItemsPromise = null;
            throw error;
        });
    }

    function renderNavSearchResults() {
        if (!navSearchInput || !navSearchResults || !searchItems) {
            return;
        }

        const query = navSearchInput.value.trim().toLocaleLowerCase("tr-TR");
        const matches = searchItems.filter((item) => {
            const searchableText = [
                item.title,
                item.description,
                item.info,
            ].join(" ").toLocaleLowerCase("tr-TR");
            return query === "" || searchableText.includes(query);
        });
        const visibleItems = (query ? matches : matches.slice().reverse()).slice(0, 6);

        if (visibleItems.length === 0) {
            showSearchMessage("Eşleşen içerik bulunamadı. Başka bir arama deneyin.");
            return;
        }

        const results = document.createDocumentFragment();
        for (const item of visibleItems) {
            const link = document.createElement("a");
            const target = new URL(
                searchToggle.dataset.libraryUrl,
                window.location.origin
            );
            target.hash = `content-${item.id}`;
            link.href = target.href;
            link.className = "nav-search-result";
            link.setAttribute("role", "listitem");

            const title = document.createElement("span");
            title.className = "nav-search-result-title";
            title.textContent = item.title;
            const description = document.createElement("span");
            description.className = "nav-search-result-description";
            description.textContent = item.description;

            link.append(title, description);
            results.append(link);
        }
        navSearchResults.replaceChildren(results);
    }

    async function loadNavSearchItems() {
        if (isLoadingSearchItems || searchItems || !searchToggle || !navSearchResults) {
            return;
        }

        isLoadingSearchItems = true;
        showSearchMessage("İçerikler yükleniyor…");
        try {
            searchItems = await loadSearchItems();
            renderNavSearchResults();
        } catch (error) {
            console.error("Navbar içerik araması yüklenemedi:", error);
            showSearchMessage("İçerikler yüklenemedi. Yeniden açıp tekrar deneyin.", "nav-search-error");
        } finally {
            isLoadingSearchItems = false;
        }
    }

    for (const toggle of popoverToggles) {
        toggle.addEventListener("click", () => {
            const popover = document.getElementById(
                toggle.getAttribute("aria-controls")
            );
            if (!popover) {
                return;
            }

            const shouldOpen = popover.hidden;
            closePopovers();
            if (!shouldOpen) {
                return;
            }

            if (
                menuToggle &&
                menuToggle.getAttribute("aria-expanded") === "true"
            ) {
                menuToggle.setAttribute("aria-expanded", "false");
                siteNavigation?.classList.remove("is-open");
            }

            popover.hidden = false;
            toggle.setAttribute("aria-expanded", "true");
            lastOpenToggle = toggle;

            if (toggle === searchToggle) {
                navSearchInput?.focus();
                if (searchItems) {
                    renderNavSearchResults();
                } else {
                    void loadNavSearchItems();
                }
            }
        });
    }

    navSearchInput?.addEventListener("input", renderNavSearchResults);

    navUtilities?.querySelectorAll(".popover-close").forEach((button) => {
        button.addEventListener("click", () => closePopovers(true));
    });

    document.addEventListener("pointerdown", (event) => {
        if (navUtilities && !navUtilities.contains(event.target)) {
            closePopovers();
        }
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && lastOpenToggle) {
            closePopovers(true);
        }
    });

    document.querySelectorAll("[data-password-toggle]").forEach((toggle) => {
        toggle.addEventListener("click", () => {
            const passwordInput = document.getElementById(
                toggle.dataset.passwordToggle
            );
            if (!passwordInput) {
                return;
            }

            const shouldShow = passwordInput.type === "password";
            passwordInput.type = shouldShow ? "text" : "password";
            toggle.setAttribute("aria-pressed", String(shouldShow));
            toggle.setAttribute(
                "aria-label",
                shouldShow ? "Şifreyi gizle" : "Şifreyi göster"
            );
        });
    });

    const revealTargets = document.querySelectorAll(
        ".hero, .topic-card, .feature-card, .featured-card, .home-stats, .home-cta, " +
        ".content-intro, .content-card, .form-card, .about-hero, .about-pillar, " +
        ".goals-section, .about-future, .about-cta"
    );
    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if ("IntersectionObserver" in window && !prefersReducedMotion) {
        document.documentElement.classList.add("has-scroll-reveal");
        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                for (const entry of entries) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);
                    }
                }
            },
            { threshold: 0.12, rootMargin: "0px 0px -24px 0px" }
        );

        revealTargets.forEach((element) => {
            element.classList.add("scroll-reveal");
            revealObserver.observe(element);
        });
    }

    const searchInput = document.querySelector("#content-search");

    // Other pages do not contain the search controls and need no API request.
    if (!searchInput) {
        return;
    }

    const clearButton = document.querySelector("#clear-search");
    const resultCount = document.querySelector("#result-count");
    const activeFilterLabel = document.querySelector("#active-filter-label");
    const noResultsMessage = document.querySelector("#no-search-results");
    const categoryButtons = Array.from(
        document.querySelectorAll(".category-filter")
    );
    const cards = Array.from(
        document.querySelectorAll(
            'section[aria-label="İçerik kartları"] > article'
        )
    );
    const cardEntries = cards.map((card) => ({
        card,
        title: card.querySelector("h2")?.textContent.trim() ?? "",
        description: card.querySelector(".card-description")?.textContent.trim() ?? "",
        info: card.querySelector(".card-detail p")?.textContent.trim() ?? "",
        category: card.dataset.category ?? "",
    }));
    let selectedCategory = "all";

    const loadErrorMessage = document.createElement("p");
    loadErrorMessage.id = "content-load-error";
    loadErrorMessage.setAttribute("role", "alert");
    loadErrorMessage.textContent =
        "İçerikler yüklenemedi. Lütfen sayfayı yenileyip tekrar deneyin.";
    loadErrorMessage.hidden = true;

    const searchSection = searchInput.closest("section");
    if (searchSection) {
        searchSection.append(loadErrorMessage);
    }

    function updateResults() {
        const query = searchInput.value.trim().toLocaleLowerCase("tr-TR");
        let visibleCount = 0;
        const selectedButton = categoryButtons.find(
            (button) => button.dataset.category === selectedCategory
        );

        if (activeFilterLabel) {
            const activeCategory = selectedCategory === "all"
                ? "Tüm kategoriler"
                : selectedButton?.childNodes[0]?.textContent.trim() ?? selectedCategory;
            activeFilterLabel.textContent = query
                ? `${activeCategory} · “${searchInput.value.trim()}”`
                : activeCategory;
        }

        for (const entry of cardEntries) {
            const searchableText = entry.title.toLocaleLowerCase("tr-TR");
            const matchesQuery = query === "" || searchableText.includes(query);
            const matchesCategory =
                selectedCategory === "all" ||
                entry.category === selectedCategory;
            const matches = matchesQuery && matchesCategory;
            entry.card.hidden = !matches;

            if (matches) {
                visibleCount += 1;
            }
        }

        if (resultCount) {
            resultCount.textContent = `${visibleCount} içerik gösteriliyor.`;
        }

        if (noResultsMessage) {
            noResultsMessage.hidden =
                cardEntries.length === 0 ||
                visibleCount > 0 ||
                (query === "" && selectedCategory === "all");
        }
    }

    searchInput.addEventListener("input", updateResults);

    categoryButtons.forEach((button) => {
        button.addEventListener("click", () => {
            selectedCategory = button.dataset.category ?? "all";

            categoryButtons.forEach((categoryButton) => {
                const isSelected = categoryButton === button;
                categoryButton.classList.toggle("is-active", isSelected);
                categoryButton.setAttribute("aria-pressed", String(isSelected));
            });

            updateResults();
        });
    });

    if (clearButton) {
        clearButton.addEventListener("click", () => {
            searchInput.value = "";
            selectedCategory = "all";
            categoryButtons.forEach((button) => {
                const isSelected = button.dataset.category === "all";
                button.classList.toggle("is-active", isSelected);
                button.setAttribute("aria-pressed", String(isSelected));
            });
            updateResults();
            searchInput.focus();
        });
    }

    async function loadContents() {
        try {
            const contents = await loadSearchItems();
            if (
                contents.length !== cardEntries.length ||
                contents.some((content) => typeof content.title !== "string")
            ) {
                throw new Error("Sunucudan geçerli bir içerik listesi alınamadı.");
            }

            searchItems = contents;
            contents.forEach((content, index) => {
                cardEntries[index].title = content.title;
                cardEntries[index].description = content.description;
                cardEntries[index].info = content.info;
            });
            updateResults();
        } catch (error) {
            console.error("İçerikler yüklenirken hata oluştu:", error);
            loadErrorMessage.hidden = false;
            updateResults();
        }
    }

    void loadContents();
})();
