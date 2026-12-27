const $ = (s, r = document) => r.querySelector(s);
const el = (t, a = {}, ...kids) => { const e = document.createElement(t); for (const [k, v] of Object.entries(a)) k === 'class' ? e.className = v : k === 'html' ? e.innerHTML = v : k.startsWith('on') ? e.addEventListener(k.slice(2), v) : e.setAttribute(k, v); kids.flat().forEach(c => e.append(c?.nodeType ? c : document.createTextNode(c ?? ''))); return e; };
const getKey = () => localStorage.getItem('ladybug_key') || '';
/* ---------- languages (i18n) ---------- */
const I18N = {"en": {"mykey": "My key", "os": "LadybugOS", "pricing": "Pricing", "docs": "API docs", "search_tools": "Search tools", "your_key": "Your key", "save": "Save", "get_free_key": "Get free key", "eyebrow": "New console, LadybugOS desktop, 360+ tools", "hero_one_key": "One key.", "hero_tools": "tools.", "hero_lede": "Pick a task, fill in one box and press the button. No coding and no sign-up needed to try it. Or open LadybugOS — a full desktop for every tool.", "hero_search": "What do you want to do? Try “mp3”, “qr” or “weather”", "cta_os": "🖥️ Open LadybugOS", "cta_tour": "Watch the 2-min tour", "cta_pricing": "Pricing & API keys", "cta_docs": "API docs ↗", "strip_kicker": "Ladybug API · 2 min film", "strip_title": "Every tool you need. One key.", "strip_sub": "Media, music, AI, scraping, business and dev tools — see what the API does in two minutes.", "strip_play": "Play the tour", "step1_saved_t": "Key saved", "step1_saved_d": "You are all set. Your key is saved in this browser.", "step1_t": "Get your free key", "step1_d": "Free, no sign-up. You get 50 test requests.", "step1_btn": "Get free key", "step1_link": "Plans and limits", "step2_t": "Pick what you want to do", "step2_d": "Choose a task below, or type what you need in the search box.", "step3_t": "Fill in the box, press the button", "step3_d": "Your result shows up right on the page, ready to play, copy or download.", "why_kicker": "Why an API?", "why_h2": "Why you need APIs", "why_p": "Instead of rebuilding downloaders, AI wrappers, scrapers and validators yourself, you call one endpoint and get a finished result. Here is what that buys you.", "why1_t": "Ship in minutes, not weeks", "why1_d": "No scraping scripts, no proxies to rotate, no broken libraries. One key and one request gets you the result — media, AI, images, data.", "why2_t": "390+ endpoints in one place", "why2_d": "Media downloads, YouTube, music, AI chat and images, scraping, business tools, anime, movies and developer utilities. One base URL, one auth header.", "why3_t": "Reliable by design", "why3_d": "Cached results, retries, key pools and clean JSON errors. Every response carries rate-limit headers so your app can back off before it is blocked.", "why4_t": "Free to start, fair to scale", "why4_d": "Claim a free test key with 50 requests in one click. Upgrade only when your project grows — no contract, no minimum.", "why5_t": "Drop-in for any stack", "why5_d": "Works from JavaScript, Python, PHP, curl, a bot, a mobile app or no-code tools. Copy the ready-made snippet from any tool page.", "why6_t": "See everything in one dashboard", "why6_d": "Your key, today’s quota, 24-hour history and top endpoints live in the My key page — plus a 2-minute tour of what you can build.", "anime_kicker": "Anime · powered by Ntandomods", "anime_h2": "Anime, built in.", "anime_p": "Anime search, reactions, pictures and lookups are part of the same key — Ladybug APIs, powered by Ntandomods.", "anime_credit": "Ladybug APIs", "powered_by": "powered by Ntandomods", "tasks_h2": "What would you like to do?", "browse_h2": "Or browse all {n} tools", "tools_count": "{n} tools", "open": "Open →", "nothing": "Nothing matches “{q}”. Try a shorter word.", "recent_h2": "Recently used", "recent_clear": "Clear", "recent_none": "", "tour_title": "Ladybug API — the 2-minute tour", "kd_title": "My key & usage", "kd_sub": "Your API key, today’s quota, and the endpoints you call most.", "kd_empty_t": "You do not have a key yet", "kd_empty_p": "Claim your one free test key (50 requests) or paste a key in the box at the top and press Save.", "kd_claim": "Claim my free test key", "kd_loading": "Loading your key…", "tier_free": "Free test key", "tier_admin": "Admin unlimited", "tier_paid": "Paid plan", "kd_left": "left", "kd_unlimited": "unlimited", "kd_unlimited_req": "Unlimited requests", "kd_used_of": "{u} of {l} used", "kd_reset_in": "resets in {h}h {m}m", "kd_no_limit": "No limit", "kd_window": "Window: rolling 24h", "kd_limit": "Free test keys: 1 per user", "kd_created": "Created {d}", "kd_copy": "Copy key", "kd_copied": "Copied", "kd_rotate": "Rotate key", "kd_need_more": "Need more requests? See plans →", "kd_last24": "Last 24 hours", "kd_ago": "24h ago", "kd_now": "now", "kd_top": "Top endpoints today", "kd_no_calls": "No calls yet today. Open any tool and run it — your calls will show up here.", "kd_calls": "{n} calls", "kd_call": "{n} call", "all_tasks": "← All tasks", "account": "Account", "try_example": "Try an example", "results_hint": "Results appear below.", "working": "Working…", "api_request": "API request", "copy_url": "Copy URL", "copy_curl": "Copy cURL", "nav_filter": "Search {n} tools…", "nav_more": "more", "nav_collapse": "Collapse"}, "fr": {"mykey": "Ma clé", "os": "LadybugOS", "pricing": "Tarifs", "docs": "Doc API", "search_tools": "Rechercher un outil", "your_key": "Votre clé", "save": "Enregistrer", "get_free_key": "Obtenir une clé gratuite", "eyebrow": "Nouvelle console, bureau LadybugOS, plus de 360 outils", "hero_one_key": "Une seule clé.", "hero_tools": "outils.", "hero_lede": "Choisissez une tâche, remplissez un champ et appuyez sur le bouton. Aucun code ni inscription pour essayer. Ou ouvrez LadybugOS — un bureau complet pour tous les outils.", "hero_search": "Que voulez-vous faire ? Essayez « mp3 », « qr » ou « météo »", "cta_os": "🖥️ Ouvrir LadybugOS", "cta_tour": "Voir la visite de 2 min", "cta_pricing": "Tarifs et clés API", "cta_docs": "Doc API ↗", "strip_kicker": "Ladybug API · film de 2 min", "strip_title": "Tous les outils dont vous avez besoin. Une clé.", "strip_sub": "Médias, musique, IA, scraping, business et outils dev — découvrez ce que l’API fait en deux minutes.", "strip_play": "Lancer la visite", "step1_saved_t": "Clé enregistrée", "step1_saved_d": "Tout est prêt. Votre clé est enregistrée dans ce navigateur.", "step1_t": "Obtenez votre clé gratuite", "step1_d": "Gratuit, sans inscription. Vous obtenez 50 requêtes de test.", "step1_btn": "Obtenir une clé gratuite", "step1_link": "Forfaits et limites", "step2_t": "Choisissez ce que vous voulez faire", "step2_d": "Sélectionnez une tâche ci-dessous ou tapez votre besoin dans la recherche.", "step3_t": "Remplissez le champ, appuyez sur le bouton", "step3_d": "Le résultat s’affiche sur la page, prêt à être lu, copié ou téléchargé.", "why_kicker": "Pourquoi une API ?", "why_h2": "Pourquoi vous avez besoin d’API", "why_p": "Au lieu de recréer téléchargeurs, wrappers IA, scrapers et validateurs, vous appelez un endpoint et obtenez un résultat fini. Voici ce que cela vous apporte.", "why1_t": "Livrez en minutes, pas en semaines", "why1_d": "Pas de scripts de scraping, pas de proxies à faire tourner, pas de bibliothèques cassées. Une clé et une requête suffisent — médias, IA, images, données.", "why2_t": "Plus de 390 endpoints au même endroit", "why2_d": "Téléchargements médias, YouTube, musique, chat IA et images, scraping, outils business, anime, films et utilitaires dev. Une seule URL, un seul en-tête d’auth.", "why3_t": "Fiable par conception", "why3_d": "Résultats en cache, nouvelles tentatives, pools de clés et erreurs JSON propres. Chaque réponse indique les limites pour que votre app ralentisse avant d’être bloquée.", "why4_t": "Gratuit pour commencer, juste à l’échelle", "why4_d": "Obtenez une clé de test gratuite avec 50 requêtes en un clic. Passez au payant seulement quand votre projet grandit — sans contrat ni minimum.", "why5_t": "Compatible avec n’importe quelle stack", "why5_d": "Fonctionne en JavaScript, Python, PHP, curl, bot, application mobile ou outils no-code. Copiez l’exemple prêt à l’emploi depuis chaque outil.", "why6_t": "Tout voir dans un seul tableau de bord", "why6_d": "Votre clé, le quota du jour, l’historique 24 h et les endpoints les plus appelés sont dans Ma clé — avec une visite de 2 minutes.", "anime_kicker": "Anime · propulsé par Ntandomods", "anime_h2": "L’anime, intégré.", "anime_p": "Recherche anime, réactions, images et fiches font partie de la même clé — Ladybug APIs, propulsé par Ntandomods.", "anime_credit": "Ladybug APIs", "powered_by": "propulsé par Ntandomods", "tasks_h2": "Que voulez-vous faire ?", "browse_h2": "Ou parcourir les {n} outils", "tools_count": "{n} outils", "open": "Ouvrir →", "nothing": "Rien ne correspond à « {q} ». Essayez un mot plus court.", "recent_h2": "Utilisés récemment", "recent_clear": "Effacer", "recent_none": "", "tour_title": "Ladybug API — la visite de 2 minutes", "kd_title": "Ma clé et utilisation", "kd_sub": "Votre clé API, le quota du jour et les endpoints les plus appelés.", "kd_empty_t": "Vous n’avez pas encore de clé", "kd_empty_p": "Obtenez votre clé de test gratuite (50 requêtes) ou collez une clé en haut et appuyez sur Enregistrer.", "kd_claim": "Obtenir ma clé de test gratuite", "kd_loading": "Chargement de votre clé…", "tier_free": "Clé de test gratuite", "tier_admin": "Admin illimité", "tier_paid": "Forfait payant", "kd_left": "restantes", "kd_unlimited": "illimité", "kd_unlimited_req": "Requêtes illimitées", "kd_used_of": "{u} sur {l} utilisées", "kd_reset_in": "réinitialisation dans {h}h {m}m", "kd_no_limit": "Sans limite", "kd_window": "Fenêtre : 24h glissantes", "kd_limit": "Clés de test gratuites : 1 par utilisateur", "kd_created": "Créée le {d}", "kd_copy": "Copier la clé", "kd_copied": "Copié", "kd_rotate": "Renouveler la clé", "kd_need_more": "Besoin de plus de requêtes ? Voir les forfaits →", "kd_last24": "Dernières 24 heures", "kd_ago": "il y a 24h", "kd_now": "maintenant", "kd_top": "Endpoints les plus appelés aujourd’hui", "kd_no_calls": "Aucun appel aujourd’hui. Ouvrez un outil et lancez-le — vos appels apparaîtront ici.", "kd_calls": "{n} appels", "kd_call": "{n} appel", "all_tasks": "← Toutes les tâches", "account": "Compte", "try_example": "Essayer un exemple", "results_hint": "Les résultats s’affichent ci-dessous.", "working": "En cours…", "api_request": "Requête API", "copy_url": "Copier l’URL", "copy_curl": "Copier cURL", "nav_filter": "Rechercher {n} outils…", "nav_more": "plus", "nav_collapse": "Réduire"}, "es": {"mykey": "Mi clave", "os": "LadybugOS", "pricing": "Precios", "docs": "Doc API", "search_tools": "Buscar herramientas", "your_key": "Tu clave", "save": "Guardar", "get_free_key": "Obtener clave gratis", "eyebrow": "Nueva consola, escritorio LadybugOS, más de 360 herramientas", "hero_one_key": "Una clave.", "hero_tools": "herramientas.", "hero_lede": "Elige una tarea, rellena un campo y pulsa el botón. Sin código ni registro para probar. O abre LadybugOS — un escritorio completo para todas las herramientas.", "hero_search": "¿Qué quieres hacer? Prueba «mp3», «qr» o «clima»", "cta_os": "🖥️ Abrir LadybugOS", "cta_tour": "Ver el tour de 2 min", "cta_pricing": "Precios y claves API", "cta_docs": "Doc API ↗", "strip_kicker": "Ladybug API · película de 2 min", "strip_title": "Todas las herramientas que necesitas. Una clave.", "strip_sub": "Medios, música, IA, scraping, negocios y herramientas dev — descubre qué hace la API en dos minutos.", "strip_play": "Reproducir el tour", "step1_saved_t": "Clave guardada", "step1_saved_d": "Todo listo. Tu clave está guardada en este navegador.", "step1_t": "Consigue tu clave gratis", "step1_d": "Gratis, sin registro. Obtienes 50 peticiones de prueba.", "step1_btn": "Obtener clave gratis", "step1_link": "Planes y límites", "step2_t": "Elige qué quieres hacer", "step2_d": "Selecciona una tarea abajo o escribe lo que necesitas en el buscador.", "step3_t": "Rellena el campo y pulsa el botón", "step3_d": "El resultado aparece en la página, listo para reproducir, copiar o descargar.", "why_kicker": "¿Por qué una API?", "why_h2": "Por qué necesitas APIs", "why_p": "En vez de reconstruir descargadores, wrappers de IA, scrapers y validadores, llamas a un endpoint y obtienes un resultado final. Esto es lo que te aporta.", "why1_t": "Lanza en minutos, no en semanas", "why1_d": "Sin scripts de scraping, sin proxies rotativos, sin librerías rotas. Una clave y una petición te dan el resultado — medios, IA, imágenes, datos.", "why2_t": "Más de 390 endpoints en un solo lugar", "why2_d": "Descargas de medios, YouTube, música, chat IA e imágenes, scraping, herramientas de negocio, anime, películas y utilidades dev. Una URL, una cabecera de auth.", "why3_t": "Fiable por diseño", "why3_d": "Resultados en caché, reintentos, pools de claves y errores JSON limpios. Cada respuesta incluye límites para que tu app frene antes de ser bloqueada.", "why4_t": "Gratis para empezar, justo para escalar", "why4_d": "Reclama una clave de prueba gratis con 50 peticiones en un clic. Mejora solo cuando tu proyecto crezca — sin contrato ni mínimo.", "why5_t": "Compatible con cualquier stack", "why5_d": "Funciona en JavaScript, Python, PHP, curl, un bot, una app móvil o herramientas no-code. Copia el ejemplo listo desde cualquier herramienta.", "why6_t": "Todo en un solo panel", "why6_d": "Tu clave, la cuota de hoy, el historial de 24 h y los endpoints más usados están en Mi clave — además de un tour de 2 minutos.", "anime_kicker": "Anime · impulsado por Ntandomods", "anime_h2": "Anime, integrado.", "anime_p": "Búsqueda de anime, reacciones, imágenes y fichas forman parte de la misma clave — Ladybug APIs, impulsado por Ntandomods.", "anime_credit": "Ladybug APIs", "powered_by": "impulsado por Ntandomods", "tasks_h2": "¿Qué te gustaría hacer?", "browse_h2": "O explora las {n} herramientas", "tools_count": "{n} herramientas", "open": "Abrir →", "nothing": "Nada coincide con «{q}». Prueba una palabra más corta.", "recent_h2": "Usadas recientemente", "recent_clear": "Borrar", "recent_none": "", "tour_title": "Ladybug API — el tour de 2 minutos", "kd_title": "Mi clave y uso", "kd_sub": "Tu clave API, la cuota de hoy y los endpoints que más llamas.", "kd_empty_t": "Aún no tienes una clave", "kd_empty_p": "Reclama tu clave de prueba gratis (50 peticiones) o pega una clave arriba y pulsa Guardar.", "kd_claim": "Reclamar mi clave de prueba gratis", "kd_loading": "Cargando tu clave…", "tier_free": "Clave de prueba gratis", "tier_admin": "Admin ilimitado", "tier_paid": "Plan de pago", "kd_left": "restantes", "kd_unlimited": "ilimitado", "kd_unlimited_req": "Peticiones ilimitadas", "kd_used_of": "{u} de {l} usadas", "kd_reset_in": "se reinicia en {h}h {m}m", "kd_no_limit": "Sin límite", "kd_window": "Ventana: 24h móviles", "kd_limit": "Claves de prueba gratis: 1 por usuario", "kd_created": "Creada el {d}", "kd_copy": "Copiar clave", "kd_copied": "Copiado", "kd_rotate": "Rotar clave", "kd_need_more": "¿Necesitas más peticiones? Ver planes →", "kd_last24": "Últimas 24 horas", "kd_ago": "hace 24h", "kd_now": "ahora", "kd_top": "Endpoints más usados hoy", "kd_no_calls": "Aún no hay llamadas hoy. Abre una herramienta y ejecútala — tus llamadas aparecerán aquí.", "kd_calls": "{n} llamadas", "kd_call": "{n} llamada", "all_tasks": "← Todas las tareas", "account": "Cuenta", "try_example": "Probar un ejemplo", "results_hint": "Los resultados aparecen abajo.", "working": "Trabajando…", "api_request": "Petición API", "copy_url": "Copiar URL", "copy_curl": "Copiar cURL", "nav_filter": "Buscar {n} herramientas…", "nav_more": "más", "nav_collapse": "Contraer"}, "pt": {"mykey": "Minha chave", "os": "LadybugOS", "pricing": "Preços", "docs": "Doc API", "search_tools": "Pesquisar ferramentas", "your_key": "Sua chave", "save": "Salvar", "get_free_key": "Obter chave grátis", "eyebrow": "Nova consola, ambiente LadybugOS, mais de 360 ferramentas", "hero_one_key": "Uma chave.", "hero_tools": "ferramentas.", "hero_lede": "Escolha uma tarefa, preencha um campo e clique no botão. Sem código nem cadastro para testar. Ou abra o LadybugOS — um ambiente completo para todas as ferramentas.", "hero_search": "O que você quer fazer? Tente “mp3”, “qr” ou “clima”", "cta_os": "🖥️ Abrir LadybugOS", "cta_tour": "Ver o tour de 2 min", "cta_pricing": "Preços e chaves API", "cta_docs": "Doc API ↗", "strip_kicker": "Ladybug API · filme de 2 min", "strip_title": "Todas as ferramentas que você precisa. Uma chave.", "strip_sub": "Mídia, música, IA, scraping, negócios e ferramentas dev — veja o que a API faz em dois minutos.", "strip_play": "Reproduzir o tour", "step1_saved_t": "Chave salva", "step1_saved_d": "Tudo pronto. Sua chave está salva neste navegador.", "step1_t": "Obtenha sua chave grátis", "step1_d": "Grátis, sem cadastro. Você recebe 50 requisições de teste.", "step1_btn": "Obter chave grátis", "step1_link": "Planos e limites", "step2_t": "Escolha o que quer fazer", "step2_d": "Selecione uma tarefa abaixo ou digite o que precisa na busca.", "step3_t": "Preencha o campo e clique no botão", "step3_d": "O resultado aparece na página, pronto para reproduzir, copiar ou baixar.", "why_kicker": "Por que uma API?", "why_h2": "Por que você precisa de APIs", "why_p": "Em vez de reconstruir downloaders, wrappers de IA, scrapers e validadores, você chama um endpoint e recebe um resultado pronto. Veja o que isso traz.", "why1_t": "Entregue em minutos, não semanas", "why1_d": "Sem scripts de scraping, sem proxies rotativos, sem bibliotecas quebradas. Uma chave e uma requisição trazem o resultado — mídia, IA, imagens, dados.", "why2_t": "Mais de 390 endpoints em um só lugar", "why2_d": "Downloads de mídia, YouTube, música, chat IA e imagens, scraping, ferramentas de negócios, anime, filmes e utilitários dev. Uma URL, um cabeçalho de auth.", "why3_t": "Confiável por design", "why3_d": "Resultados em cache, novas tentativas, pools de chaves e erros JSON limpos. Cada resposta traz limites para seu app desacelerar antes de ser bloqueado.", "why4_t": "Grátis para começar, justo para escalar", "why4_d": "Obtenha uma chave de teste grátis com 50 requisições em um clique. Faça upgrade só quando o projeto crescer — sem contrato nem mínimo.", "why5_t": "Funciona com qualquer stack", "why5_d": "Funciona em JavaScript, Python, PHP, curl, um bot, app mobile ou ferramentas no-code. Copie o exemplo pronto de qualquer ferramenta.", "why6_t": "Tudo em um só painel", "why6_d": "Sua chave, a cota de hoje, o histórico de 24 h e os endpoints mais usados estão em Minha chave — além de um tour de 2 minutos.", "anime_kicker": "Anime · powered by Ntandomods", "anime_h2": "Anime, integrado.", "anime_p": "Busca de anime, reações, imagens e fichas fazem parte da mesma chave — Ladybug APIs, powered by Ntandomods.", "anime_credit": "Ladybug APIs", "powered_by": "powered by Ntandomods", "tasks_h2": "O que você gostaria de fazer?", "browse_h2": "Ou explore as {n} ferramentas", "tools_count": "{n} ferramentas", "open": "Abrir →", "nothing": "Nada corresponde a “{q}”. Tente uma palavra mais curta.", "recent_h2": "Usadas recentemente", "recent_clear": "Limpar", "recent_none": "", "tour_title": "Ladybug API — o tour de 2 minutos", "kd_title": "Minha chave e uso", "kd_sub": "Sua chave API, a cota de hoje e os endpoints que você mais chama.", "kd_empty_t": "Você ainda não tem uma chave", "kd_empty_p": "Resgate sua chave de teste grátis (50 requisições) ou cole uma chave acima e clique em Salvar.", "kd_claim": "Resgatar minha chave de teste grátis", "kd_loading": "Carregando sua chave…", "tier_free": "Chave de teste grátis", "tier_admin": "Admin ilimitado", "tier_paid": "Plano pago", "kd_left": "restantes", "kd_unlimited": "ilimitado", "kd_unlimited_req": "Requisições ilimitadas", "kd_used_of": "{u} de {l} usadas", "kd_reset_in": "reinicia em {h}h {m}m", "kd_no_limit": "Sem limite", "kd_window": "Janela: 24h móveis", "kd_limit": "Chaves de teste grátis: 1 por usuário", "kd_created": "Criada em {d}", "kd_copy": "Copiar chave", "kd_copied": "Copiado", "kd_rotate": "Rotacionar chave", "kd_need_more": "Precisa de mais requisições? Ver planos →", "kd_last24": "Últimas 24 horas", "kd_ago": "há 24h", "kd_now": "agora", "kd_top": "Endpoints mais usados hoje", "kd_no_calls": "Nenhuma chamada hoje. Abra uma ferramenta e execute — suas chamadas aparecerão aqui.", "kd_calls": "{n} chamadas", "kd_call": "{n} chamada", "all_tasks": "← Todas as tarefas", "account": "Conta", "try_example": "Testar um exemplo", "results_hint": "Os resultados aparecem abaixo.", "working": "Trabalhando…", "api_request": "Requisição API", "copy_url": "Copiar URL", "copy_curl": "Copiar cURL", "nav_filter": "Pesquisar {n} ferramentas…", "nav_more": "mais", "nav_collapse": "Recolher"}, "sw": {"mykey": "Ufunguo wangu", "os": "LadybugOS", "pricing": "Bei", "docs": "Nyaraka za API", "search_tools": "Tafuta zana", "your_key": "Ufunguo wako", "save": "Hifadhi", "get_free_key": "Pata ufunguo bila malipo", "eyebrow": "Konsoli mpya, dawati la LadybugOS, zana 360+", "hero_one_key": "Ufunguo mmoja.", "hero_tools": "zana.", "hero_lede": "Chagua kazi, jaza sehemu moja na bonyeza kitufe. Hakuna kodi wala usajili ili kujaribu. Au fungua LadybugOS — dawati kamili kwa kila zana.", "hero_search": "Unataka kufanya nini? Jaribu “mp3”, “qr” au “hali ya hewa”", "cta_os": "🖥️ Fungua LadybugOS", "cta_tour": "Tazama ziara ya dakika 2", "cta_pricing": "Bei na funguo za API", "cta_docs": "Nyaraka za API ↗", "strip_kicker": "Ladybug API · filamu ya dakika 2", "strip_title": "Zana zote unazohitaji. Ufunguo mmoja.", "strip_sub": "Midia, muziki, AI, scraping, biashara na zana za dev — ona API inafanya nini kwa dakika mbili.", "strip_play": "Cheza ziara", "step1_saved_t": "Ufunguo umehifadhiwa", "step1_saved_d": "Uko tayari. Ufunguo wako umehifadhiwa kwenye kivinjari hiki.", "step1_t": "Pata ufunguo wako bila malipo", "step1_d": "Bila malipo, hakuna usajili. Unapata maombi 50 ya majaribio.", "step1_btn": "Pata ufunguo bila malipo", "step1_link": "Mipango na mipaka", "step2_t": "Chagua unachotaka kufanya", "step2_d": "Chagua kazi hapa chini, au andika unachohitaji kwenye sehemu ya utafutaji.", "step3_t": "Jaza sehemu, bonyeza kitufe", "step3_d": "Matokeo yanaonekana kwenye ukurasa, tayari kucheza, kunakili au kupakua.", "why_kicker": "Kwa nini API?", "why_h2": "Kwa nini unahitaji API", "why_p": "Badala ya kujenga upya downloaders, wrappers za AI, scrapers na validators, unapiga endpoint moja na kupata matokeo tayari. Hivi ndivyo inavyokusaidia.", "why1_t": "Sambaza kwa dakika, si wiki", "why1_d": "Hakuna script za scraping, proxies za kuzungusha, au libraries zilizovunjika. Ufunguo mmoja na ombi moja hukupa matokeo — midia, AI, picha, data.", "why2_t": "Endpoints 390+ mahali pamoja", "why2_d": "Upakuaji wa midia, YouTube, muziki, gumzo la AI na picha, scraping, zana za biashara, anime, filamu na huduma za dev. URL moja, kichwa kimoja cha uthibitishaji.", "why3_t": "Inategemewa kwa muundo", "why3_d": "Matokeo yaliyohifadhiwa, kurudia, pools za funguo na makosa safi ya JSON. Kila jibu lina mipaka ili app yako ipunguze kasi kabla ya kuzuiwa.", "why4_t": "Bila malipo kuanza, haki kukua", "why4_d": "Pata ufunguo wa majaribio bila malipo na maombi 50 kwa mbofyo mmoja. Boresha tu mradi wako unapokua — hakuna mkataba wala kiwango cha chini.", "why5_t": "Inafanya kazi na stack yoyote", "why5_d": "Inafanya kazi kwa JavaScript, Python, PHP, curl, bot, app ya simu au zana za no-code. Nakili mfano tayari kutoka zana yoyote.", "why6_t": "Ona kila kitu kwenye dashibodi moja", "why6_d": "Ufunguo wako, kiwango cha leo, historia ya saa 24 na endpoints zinazotumika zaidi ziko kwenye Ufunguo wangu — pamoja na ziara ya dakika 2.", "anime_kicker": "Anime · imeendeshwa na Ntandomods", "anime_h2": "Anime, imejengwa ndani.", "anime_p": "Utafutaji wa anime, miitikio, picha na taarifa ni sehemu ya ufunguo huo — Ladybug APIs, imeendeshwa na Ntandomods.", "anime_credit": "Ladybug APIs", "powered_by": "imeendeshwa na Ntandomods", "tasks_h2": "Ungependa kufanya nini?", "browse_h2": "Au vinjari zana zote {n}", "tools_count": "zana {n}", "open": "Fungua →", "nothing": "Hakuna kinacholingana na “{q}”. Jaribu neno fupi.", "recent_h2": "Zilizotumika hivi karibuni", "recent_clear": "Futa", "recent_none": "", "tour_title": "Ladybug API — ziara ya dakika 2", "kd_title": "Ufunguo wangu na matumizi", "kd_sub": "Ufunguo wako wa API, kiwango cha leo, na endpoints unazopiga zaidi.", "kd_empty_t": "Huna ufunguo bado", "kd_empty_p": "Pata ufunguo wako wa majaribio bila malipo (maombi 50) au bandika ufunguo juu na bonyeza Hifadhi.", "kd_claim": "Pata ufunguo wangu wa majaribio", "kd_loading": "Inapakia ufunguo wako…", "tier_free": "Ufunguo wa majaribio bila malipo", "tier_admin": "Admin bila kikomo", "tier_paid": "Mpango wa malipo", "kd_left": "zimesalia", "kd_unlimited": "bila kikomo", "kd_unlimited_req": "Maombi bila kikomo", "kd_used_of": "{u} kati ya {l} yametumika", "kd_reset_in": "inaanza upya baada ya {h}h {m}m", "kd_no_limit": "Hakuna kikomo", "kd_window": "Dirisha: saa 24 zinazosogea", "kd_limit": "Funguo za majaribio bila malipo: 1 kwa mtumiaji", "kd_created": "Imeundwa {d}", "kd_copy": "Nakili ufunguo", "kd_copied": "Imenakiliwa", "kd_rotate": "Badilisha ufunguo", "kd_need_more": "Unahitaji maombi zaidi? Tazama mipango →", "kd_last24": "Saa 24 zilizopita", "kd_ago": "saa 24 zilizopita", "kd_now": "sasa", "kd_top": "Endpoints zinazotumika zaidi leo", "kd_no_calls": "Hakuna miito bado leo. Fungua zana yoyote na iendeshe — miito yako itaonekana hapa.", "kd_calls": "miito {n}", "kd_call": "mti {n}", "all_tasks": "← Kazi zote", "account": "Akaunti", "try_example": "Jaribu mfano", "results_hint": "Matokeo yanaonekana hapa chini.", "working": "Inafanya kazi…", "api_request": "Ombi la API", "copy_url": "Nakili URL", "copy_curl": "Nakili cURL", "nav_filter": "Tafuta zana {n}…", "nav_more": "zaidi", "nav_collapse": "Kunja"}};

const LANGS = [['en', 'English'], ['fr', 'Français'], ['es', 'Español'], ['pt', 'Português'], ['sw', 'Kiswahili']];
let LANG = (() => { try { const l = localStorage.getItem('lb_lang'); return I18N[l] ? l : 'en'; } catch { return 'en'; } })();
function tr(key, vars) {
  const d = I18N[LANG] || I18N.en;
  let out = (d && d[key] != null ? d[key] : I18N.en[key]);
  if (out == null) out = key;
  if (vars) for (const [k, v] of Object.entries(vars)) out = out.replace(new RegExp('\\{' + k + '\\}', 'g'), v);
  return out;
}
function setLang(l) {
  if (!I18N[l]) return;
  LANG = l;
  try { localStorage.setItem('lb_lang', l); } catch {}
  document.documentElement.lang = l;
  const sel = document.getElementById('langsel'); if (sel) sel.value = l;
  applyStaticI18n();
  const id = location.hash.slice(1) || 'home';
  if (id === 'key') keyDashboard(); else if (id && id !== 'home') open(id); else home();
  toast(({ en: 'Language: English', fr: 'Langue : Français', es: 'Idioma: Español', pt: 'Idioma: Português', sw: 'Lugha: Kiswahili' })[l] || 'Language changed');
}
function applyStaticI18n() {
  const set = (sel, txt) => { const n = document.querySelector(sel); if (n) n.textContent = txt; };
  set('#mykeylink', tr('mykey'));
  const os = document.querySelector('.oslink'); if (os) os.textContent = tr('os');
  const links = document.querySelectorAll('.toplinks .docs');
  if (links[2]) links[2].textContent = tr('pricing');
  if (links[3]) links[3].textContent = tr('docs');
  const st = document.querySelector('#palettebtn .st'); if (st) st.textContent = tr('search_tools');
  const kl = document.querySelector('#keyform label'); if (kl) kl.textContent = tr('your_key');
  const kb = document.getElementById('keybtn'); if (kb) kb.textContent = tr('save');
  const fk = document.getElementById('freekeybtn'); if (fk && !getKey()) fk.textContent = tr('get_free_key');
  const inp = document.getElementById('apikey'); if (inp) inp.placeholder = tr('get_free_key');
  document.documentElement.lang = LANG;
}
/* Recently used tools (stored in this browser only). */
function recentTools() { try { const a = JSON.parse(localStorage.getItem('lb_recent') || '[]'); return Array.isArray(a) ? a.filter(id => TOOLS.some(t => t.id === id)) : []; } catch { return []; } }
function rememberTool(id) {
  if (!id || id === 'key' || id === 'home') return;
  try { const a = recentTools().filter(x => x !== id); a.unshift(id); localStorage.setItem('lb_recent', JSON.stringify(a.slice(0, 8))); } catch {}
}
function clearRecent() { try { localStorage.removeItem('lb_recent'); } catch {} home(); }
/* Favorites: star any tool, stored in this browser only. */
function favTools() { try { const a = JSON.parse(localStorage.getItem('lb_favs') || '[]'); return Array.isArray(a) ? a.filter(id => TOOLS.some(t => t.id === id)) : []; } catch { return []; } }
function isFav(id) { return favTools().includes(id); }
function toggleFav(id) {
  if (!id) return false;
  let a = favTools();
  const had = a.includes(id);
  a = had ? a.filter(x => x !== id) : [id, ...a];
  try { localStorage.setItem('lb_favs', JSON.stringify(a.slice(0, 30))); } catch {}
  toast(had ? 'Removed from favorites' : 'Added to favorites ★');
  return !had;
}
function starBtn(id, cls) {
  const on = isFav(id);
  const b = el('button', { class: (cls || 'star') + (on ? ' on' : ''), type: 'button', 'aria-label': on ? 'Remove from favorites' : 'Add to favorites', title: on ? 'Remove from favorites' : 'Add to favorites' }, on ? '★' : '☆');
  b.addEventListener('click', e => { e.stopPropagation(); e.preventDefault(); const now = toggleFav(id); b.textContent = now ? '★' : '☆'; b.classList.toggle('on', now); b.setAttribute('aria-label', now ? 'Remove from favorites' : 'Add to favorites'); if (location.hash === '#home' || location.hash === '') home(); });
  return b;
}
function favBlock() {
  const ids = favTools();
  if (!ids.length) return el('span', { hidden: '' });
  return el('section', { class: 'recent-block fav-block', 'aria-label': 'Favorites' },
    el('div', { class: 'recent-head' }, el('h2', {}, '★ Favorites'), el('span', { class: 'recent-count' }, ids.length + (ids.length === 1 ? ' tool' : ' tools'))),
    el('div', { class: 'recent-row' }, ids.map(id => { const tl = TOOLS.find(x => x.id === id); return el('span', { class: 'fav-chip' },
      el('button', { class: 'recent-chip', type: 'button', onclick: () => open(id) }, el('span', { class: 'ic', html: groupIcon(tl.g) }), el('b', {}, tl.name)),
      starBtn(id, 'star small')) })));
}

function recentBlock() {
  const ids = recentTools();
  if (!ids.length) return el('span', { hidden: '' });
  return el('section', { class: 'recent-block', 'aria-label': tr('recent_h2') },
    el('div', { class: 'recent-head' }, el('h2', {}, tr('recent_h2')), el('button', { class: 'recent-clear', type: 'button', onclick: clearRecent }, tr('recent_clear'))),
    el('div', { class: 'recent-row' }, ids.map(id => { const tl = TOOLS.find(x => x.id === id); return el('button', { class: 'recent-chip', type: 'button', onclick: () => open(id) }, el('span', { class: 'ic', html: groupIcon(tl.g) }), el('b', {}, tl.name)); })));
}


let CALLS = [];
async function api(path, { method = 'GET', json, form, blob } = {}) {
  const call = { method, path, json, t0: performance.now() };
  CALLS.push(call);
  const h = { 'X-API-Key': getKey() };
  let body;
  if (json) { h['Content-Type'] = 'application/json'; body = JSON.stringify(json); }
  if (form) body = form;
  const r = await fetch(path, { method, headers: h, body });
  call.ms = Math.round(performance.now() - call.t0);
  call.status = r.status;
  if (!r.ok) {
    let d = ''; try { const j = await r.json(); d = typeof j.detail === 'string' ? j.detail : JSON.stringify(j.detail); } catch { d = r.statusText; }
    const e = new Error(d || 'Request failed'); e.status = r.status; throw e;
  }
  const ct = r.headers.get('content-type') || '';
  if (blob || !ct.includes('json')) return { blob: await r.blob(), type: ct };
  return r.json();
}
const qs = o => new URLSearchParams(Object.entries(o).filter(([, v]) => v !== '' && v != null)).toString();
const bytes = n => n > 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB';
const mins = s => s ? `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}` : '';
function saveBlob(blob, name) { const u = URL.createObjectURL(blob); const a = el('a', { href: u, download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 5000); }

/* Save one file from an API JSON response ({file:{download_url,filename,size}}) in a click.
   Downloads can take a minute on a small instance, so show elapsed seconds and, on failure, say what to
   do about it right under the button instead of only flashing a toast. */
function grabHint(e) {
  const m = (e && e.message) || String(e);
  if (/429|unusual traffic|captcha|blocked this server/i.test(m))
    return 'YouTube is blocking this server\'s IP (HTTP 429). Cookies will not fix that: set YT_PROXY (or YT_PROXY_URL) to rotate IPs, or add VIDKRAKEN_API_KEY / VDA_API_KEY as the paid fallback.';
  if (/timed out|timeout/i.test(m)) return 'The download timed out — retry, or pick a shorter lower-quality result.';
  if (/Private video|age-restricted|members-only|not available in your country/i.test(m)) return m + ' Retrying will not help.';
  if (/not enabled|_API_KEY is not set/i.test(m)) return m;
  return m;
}
async function grab(url, btn, label) {
  const was = btn.textContent;
  const card = btn.closest('.card');
  let note = card && card.querySelector('.grabnote');
  if (card && !note) { note = el('div', { class: 'meta grabfail' }); card.append(note); }
  if (note) { note.textContent = ''; note.classList.remove('grabfail'); }
  let secs = 0;
  btn.disabled = true; btn.textContent = '0:00 · working…';
  const tick = setInterval(() => {
    secs++;
    btn.textContent = `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')} · working…`;
  }, 1000);
  try {
    const j = await api(url);
    if (!j.file) throw new Error('No file in the response');
    const { blob } = await api(j.file.download_url, { blob: true });
    saveBlob(blob, j.file.filename);
    btn.textContent = 'Saved · ' + bytes(j.file.size);
    if (note) note.textContent = '';
    toast(label ? label : 'Saved ' + j.file.filename);
  } catch (e) {
    btn.textContent = was;
    const hint = grabHint(e);
    if (note) { note.textContent = 'Failed: ' + hint; note.classList.add('grabfail'); }
    toast('Failed: ' + (e && e.status ? e.status + ' ' : '') + hint.slice(0, 90));
  } finally { clearInterval(tick); btn.disabled = false; }
}

/* ---------- renderers ---------- */
const R = {
  invoice: d => el('div', { class: 'card' }, el('div', { class: 'bar' }, el('span', {}, `Total ${d.invoice.currency} ${d.invoice.total.toFixed(2)} · due ${d.invoice.due_date}`), el('button', { class: 'sm', onclick: () => saveBlob(new Blob([d.html], { type: 'text/html' }), (d.invoice.number || 'invoice') + '.html') }, 'Download')), el('iframe', { sandbox: '', srcdoc: d.html, style: 'width:100%;height:480px;border:0;background:#fff' }), copyBar('JSON', JSON.stringify(d.invoice, null, 2))),
  json: d => el('div', { class: 'card' }, copyBar('Response', JSON.stringify(d, null, 2)), el('pre', { class: 'json' }, JSON.stringify(d, null, 2))),
  text: d => el('div', { class: 'card' }, copyBar(`${d.provider || ''} ${d.model || ''}`.trim(), d.text), el('div', { class: 'text' }, d.text),
    d.seo ? el('pre', { class: 'json', style: 'margin-top:14px' }, JSON.stringify(d.seo, null, 2)) : ''),
  image: ({ blob, name }) => { const u = URL.createObjectURL(blob); return el('div', { class: 'card pic' }, el('div', { class: 'bar' }, el('span', {}, `${bytes(blob.size)}`), el('button', { class: 'sm', onclick: () => saveBlob(blob, name) }, 'Save image')), el('img', { src: u, alt: 'Result' })); },
  c42image: d => { const src = d.url || (d.base64 ? (d.base64.startsWith('data:') ? d.base64 : 'data:image/png;base64,' + d.base64) : ''); return el('div', { class: 'card pic' }, el('div', { class: 'bar' }, el('span', {}, `${d.width || ''}x${d.height || ''}`), src.startsWith('http') ? el('a', { class: 'sm', href: src, target: '_blank', rel: 'noopener' }, 'Open image') : ''), el('img', { src, alt: 'Result' })); },
  c42audio: d => { const src = d.is_url ? d.audio : (d.audio.startsWith('data:') ? d.audio : 'data:audio/mpeg;base64,' + d.audio); return el('div', { class: 'card' }, el('audio', { src, controls: '', style: 'width:100%' })); },
  aidetect: d => el('div', { class: 'card' }, copyBar(d.verdict, `${d.ai_percent}% AI · ${d.human_percent}% human`),
    el('div', { class: 'text' }, el('b', {}, `${d.ai_percent}% AI-written`), ` · ${d.human_percent}% human · ${d.words} words · verdict: ${d.verdict}`, d.note ? el('div', { class: 'meta', style: 'margin-top:8px' }, d.note) : ''),
    d.sentences && d.sentences.length ? el('ol', { style: 'margin-top:12px;padding-left:20px' }, d.sentences.map(x => el('li', {}, x))) : ''),
  ascii: d => el('div', { class: 'card' }, copyBar('ASCII', d.ascii), el('pre', { class: 'json', style: 'line-height:1;font-size:8px' }, d.ascii)),
  audio: ({ blob, name }) => { const u = URL.createObjectURL(blob); return el('div', { class: 'card' }, el('audio', { src: u, controls: '', style: 'width:100%' }), el('div', { class: 'actions', style: 'margin-top:12px' }, el('button', { class: 'go', onclick: () => saveBlob(blob, name) }, 'Save MP3'))); },
  sc: d => {
    const list = (d.tracks && d.tracks.items) || (d.playlists && d.playlists.items) || (d.albums && d.albums.items) || (d.users && d.users.items) || d.items || (Array.isArray(d.results) ? d.results : null) || (d.title || d.name ? [d] : []);
    const num = n => n == null ? '' : n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e3 ? (n / 1e3).toFixed(1) + 'K' : String(n);
    const one = m => {
      const link = m.permalink || m.permalinkUrl || m.url;
      const who = m.user && (m.user.name || m.user.username);
      const meta = [who, m.durationText, m.genre, m.trackCount != null && m.type !== 'track' && m.type !== 'user' ? m.trackCount + ' tracks' : '', m.followerCount != null ? num(m.followerCount) + ' followers' : '', m.playCount != null ? '▶ ' + num(m.playCount) : '', (m.likeCount ?? m.likesCount) != null ? '♥ ' + num(m.likeCount ?? m.likesCount) : ''].filter(Boolean).join('  ·  ');
      return el('div', { class: 'card media' }, (m.artworkUrl || m.avatarUrl) ? el('img', { src: m.artworkUrl || m.avatarUrl, alt: '', loading: 'lazy', referrerpolicy: 'no-referrer' }) : el('div'),
        el('div', {}, el('h2', {}, m.title || m.name || 'Untitled'), el('div', { class: 'meta' }, meta),
          link ? el('div', { class: 'actions', style: 'margin-top:8px' }, el('a', { class: 'sm', href: link, target: '_blank', rel: 'noopener' }, 'Open on SoundCloud')) : ''));
    };
    return el('div', {}, list.length ? list.map(one) : el('div', { class: 'card' }, 'Nothing found.'),
      el('details', { style: 'margin-top:12px' }, el('summary', {}, 'Raw JSON'), el('pre', { class: 'json' }, JSON.stringify(d, null, 2))));
  },
  ttaimg: ({ blob, name }) => { const u = URL.createObjectURL(blob); return el('div', { class: 'card' }, el('img', { src: u, alt: name, style: 'max-width:100%;background:#fff;padding:8px;border-radius:8px' }), el('div', { class: 'actions', style: 'margin-top:12px' }, el('button', { class: 'go', onclick: () => saveBlob(blob, name) }, 'Save image'))); },
  ttapdf: ({ blob, name }) => { const u = URL.createObjectURL(blob); return el('div', { class: 'card' }, el('iframe', { src: u, style: 'width:100%;height:520px;border:0;border-radius:8px;background:#fff' }), el('div', { class: 'actions', style: 'margin-top:12px' }, el('button', { class: 'go', onclick: () => saveBlob(blob, name) }, 'Save PDF'))); },
  stems: d => {
    const rows = [['vocals_url', 'Vocals'], ['drums_url', 'Drums'], ['bass_url', 'Bass'], ['other_url', 'Other (instruments)']].filter(([k]) => d[k]);
    return el('div', { class: 'card' }, el('h2', {}, 'Your stems'), el('div', { class: 'meta' }, 'The provider hosts these files, so open or save them soon. Some browsers block playing plain http audio here: use Open if a player stays empty.'),
      rows.map(([k, label]) => el('div', { style: 'margin:14px 0' }, el('b', {}, label), el('audio', { src: d[k], controls: '', preload: 'none', style: 'width:100%;margin-top:6px' }),
        el('div', { class: 'actions', style: 'margin-top:6px' }, el('a', { class: 'sm', href: d[k], target: '_blank', rel: 'noopener' }, 'Open / save')))),
      el('details', {}, el('summary', {}, 'Raw JSON'), el('pre', { class: 'json' }, JSON.stringify(d, null, 2))));
  },
  imgintel: d => {
    const rows = [];
    const add = (k, v) => { if (v !== undefined && v !== null && v !== '') rows.push([k, v]); };
    const q = d.quality && d.quality.score !== undefined ? d.quality : (d.score !== undefined ? d : null);
    const sw = d.colors || d.dominantColors;
    add('Format', d.image && `${d.image.format} · ${d.image.width}×${d.image.height}`);
    const bl = d.blur || (d.isBlurry !== undefined ? d : null);
    if (bl) { add('Sharpness', `${bl.sharpness}/100`); add('Blurry', bl.isBlurry ? 'yes' : 'no'); }
    const ex = d.exposure && d.exposure.label ? d.exposure : null;
    if (ex) { add('Exposure', ex.label); add('Brightness', d.brightness && `${d.brightness.mean} (${d.brightness.label})`); add('Contrast', d.contrast && `${d.contrast.stdDev} (${d.contrast.label})`); }
    const sat = d.saturation && typeof d.saturation === 'object' ? d.saturation : (d.mean !== undefined && d.label ? d : null);
    if (sat) add('Saturation', `${sat.mean} (${sat.label})`);
    if (d.classification) { add('Verdict', d.classification === 'safe' ? 'Safe for work' : 'Not safe for work'); add('NSFW score', d.nsfwScore); }
    return el('div', { class: 'card' },
      q ? el('div', { class: 'score' }, el('div', { class: 'ring', style: `--p:${q.score};--c:${q.score >= 80 ? 'var(--ok)' : q.score >= 55 ? 'var(--warn)' : 'var(--red)'}` }, el('span', {}, q.score)), el('div', {}, el('b', {}, 'Quality score'), el('div', { class: 'meta' }, q.factors ? Object.entries(q.factors).map(([k, x]) => `${k} ${x}`).join(' · ') : ''))) : '',
      rows.length ? el('ul', { class: 'list' }, rows.map(([k, x]) => el('li', {}, el('b', {}, k + ': '), String(x)))) : '',
      Array.isArray(sw) && sw.length ? el('div', { class: 'swatches' }, sw.map(c => el('div', { class: 'sw' }, el('div', { style: `background:${c.hex}` }), el('div', {}, c.hex, el('br'), Math.round(c.fraction * 100) + '%')))) : '',
      el('details', { style: 'margin-top:12px' }, el('summary', {}, 'Raw JSON'), el('pre', { class: 'json' }, JSON.stringify(d, null, 2))));
  },
  colors: d => el('div', { class: 'card' }, el('div', { class: 'swatches' }, d.colors.map(c => el('div', { class: 'sw' }, el('div', { style: `background:${c.hex}` }), el('div', {}, c.hex, el('br'), c.percent + '%'))))),
  audit: d => {
    const c = d.score >= 80 ? 'var(--ok)' : d.score >= 55 ? 'var(--warn)' : 'var(--red)';
    return el('div', { class: 'card' },
      el('div', { class: 'score' }, el('div', { class: 'ring', style: `--p:${d.score};--c:${c}` }, el('span', {}, d.score)), el('div', {}, el('b', {}, d.title || d.url), el('div', { class: 'meta' }, `${d.issues.length} to fix, ${d.passed.length} passed`))),
      d.issues.length ? [el('h4', {}, 'To fix'), el('ul', { class: 'list bad' }, d.issues.map(i => el('li', {}, i)))] : '',
      el('h4', {}, 'Passed'), el('ul', { class: 'list good' }, d.passed.map(i => el('li', {}, i))));
  },
  links: d => el('div', { class: 'card' }, el('p', {}, `Checked ${d.checked} links. `, el('b', {}, `${d.broken_count} broken.`)),
    el('table', {}, el('tr', {}, el('th', {}, 'Status'), el('th', {}, 'URL')), d.all.map(x => el('tr', {}, el('td', {}, el('span', { class: 'pill' + (x.status && x.status < 400 ? '' : ' bad') }, x.status ?? x.error)), el('td', { class: 'mono' }, x.url))))),
  music: d => {
    const items = d.results || [];
    const one = m => {
      const slot = el('div', { class: 'actions' });
      const btn = el('button', { class: 'sm', onclick: async () => {
        btn.disabled = true; btn.textContent = 'Fetching…';
        try {
          const j = await api('/v1/music/download?' + qs({ id: m.id }));
          const { blob } = await api(j.file.download_url, { blob: true });
          saveBlob(blob, j.file.filename); btn.textContent = 'Saved (' + bytes(j.file.size) + ')';
        } catch (e) { btn.textContent = 'Failed: ' + e.message; } btn.disabled = false;
      } }, 'Download');
      slot.append(btn, m.page_url ? el('a', { class: 'sm', href: m.page_url, target: '_blank', rel: 'noopener' }, 'Source page') : '');
      return el('div', { class: 'card media' }, m.thumbnail ? el('img', { src: m.thumbnail, alt: '', referrerpolicy: 'no-referrer' }) : el('div'),
        el('div', {}, el('h2', {}, m.title), el('div', { class: 'meta' }, [m.artist, mins(m.duration), m.source, m.license, m.commercial_use === false ? 'non-commercial' : ''].filter(Boolean).join('  ·  ')),
          m.preview_url && m.source !== 'archive' ? el('audio', { src: m.preview_url, controls: '', preload: 'none', style: 'width:100%;margin:8px 0' }) : '', slot,
          el('div', { class: 'meta mono', style: 'word-break:break-all' }, 'API: ' + location.origin + '/v1/music/download?id=' + m.id),
          el('div', { class: 'meta' }, m.attribution)));
    };
    return el('div', {}, d.errors ? el('div', { class: 'meta' }, 'Some sources failed: ' + JSON.stringify(d.errors)) : '', items.length ? items.map(one) : el('div', { class: 'empty card' }, 'Nothing found.'));
  },
  lyrics: d => el('div', { class: 'card' }, copyBar(`${d.title || ''} · ${d.artist || ''}`, d.lyrics || ''), el('div', { class: 'text', style: 'white-space:pre-wrap' }, d.lyrics || 'No lyrics found.')),
  musicfile: d => el('div', { class: 'card media' }, el('div'), el('div', {}, el('h2', {}, d.title), el('div', { class: 'meta' }, [d.artist, d.license].filter(Boolean).join('  ·  ')),
    (() => { const h = el('div', {}, 'Fetching file…'); api(d.file.download_url, { blob: true }).then(({ blob }) => h.replaceChildren(el('audio', { src: URL.createObjectURL(blob), controls: '' }), el('button', { class: 'go', onclick: () => saveBlob(blob, d.file.filename) }, `Save (${bytes(d.file.size)})`))).catch(e => h.replaceChildren(e.message)); return h; })(),
    el('div', { class: 'meta' }, d.attribution))),
  media: d => {
    const f = d.file, isA = d.type === 'audio';
    const holder = el('div', {}, el('div', { class: 'loading' }, el('i'), el('i'), el('i'), 'Fetching file…'));
    api(f.download_url, { blob: true }).then(({ blob }) => {
      const u = URL.createObjectURL(blob);
      holder.replaceChildren(el(isA ? 'audio' : 'video', { src: u, controls: '' }), el('button', { class: 'go', onclick: () => saveBlob(blob, f.filename) }, `Save ${isA ? 'MP3' : 'MP4'} (${bytes(f.size)})`));
    }).catch(e => holder.replaceChildren(el('div', { class: 'err card' }, grabHint(e))));
    return el('div', { class: 'card media' }, d.thumbnail ? el('img', { src: d.thumbnail, alt: '' }) : el('div'), el('div', {}, el('h2', {}, d.title || f.filename), el('div', { class: 'meta' }, [d.uploader, mins(d.duration)].filter(Boolean).join('  ·  '), `  ·  link works for ${d.expires_in_minutes} min`), holder));
  },
  info: d => el('div', { class: 'card media' }, d.thumbnail ? el('img', { src: d.thumbnail, alt: '' }) : el('div'), el('div', {}, el('h2', {}, d.title), el('div', { class: 'meta' }, [d.uploader, mins(d.duration)].filter(Boolean).join('  ·  ')), d.heights?.length ? el('div', {}, 'Qualities: ' + d.heights.map(h => h + 'p').join(', ')) : '')),
  pic: d => el('div', { class: 'card pic' }, el('div', { class: 'bar' }, el('span', {}, [d.anime, d.artist && 'art by ' + d.artist, d.provider].filter(Boolean).join('  ·  ')), el('a', { class: 'sm', href: d.url, target: '_blank', rel: 'noopener' }, 'Open')), el('img', { src: d.url, alt: 'Result', referrerpolicy: 'no-referrer' })),
  anime: d => {
    const items = d.results || [d];
    const one = m => el('div', { class: 'card media' }, m.cover ? el('img', { src: m.cover, alt: '', referrerpolicy: 'no-referrer' }) : el('div'),
      el('div', {}, el('h2', {}, m.title || m.name), el('div', { class: 'meta' }, [m.format, m.year, m.episodes && m.episodes + ' eps', m.status, m.score && '★ ' + m.score + '/100', m.studio].filter(Boolean).join('  ·  ')),
        m.genres?.length ? el('div', { class: 'meta' }, m.genres.join(', ')) : '', m.description ? el('p', {}, m.description.length > 420 ? m.description.slice(0, 420) + '…' : m.description) : '',
        el('div', { class: 'actions' }, m.url ? el('a', { class: 'sm', href: m.url, target: '_blank', rel: 'noopener' }, 'AniList') : '', m.trailer ? el('a', { class: 'sm', href: m.trailer, target: '_blank', rel: 'noopener' }, 'Trailer') : '')));
    return el('div', {}, items.length ? items.map(one) : el('div', { class: 'empty card' }, 'Nothing found.'));
  },
  character: d => el('div', { class: 'card media' }, d.image ? el('img', { src: d.image, alt: '', referrerpolicy: 'no-referrer' }) : el('div'),
    el('div', {}, el('h2', {}, d.name), el('div', { class: 'meta' }, [d.native, d.gender, d.age && 'age ' + d.age].filter(Boolean).join('  ·  ')), el('p', {}, (d.description || '').slice(0, 500)),
      d.appears_in?.length ? el('div', { class: 'meta' }, 'Appears in: ' + d.appears_in.join(', ')) : '')),
  quote: d => el('div', { class: 'card' }, copyBar(`${d.character} · ${d.anime}`, d.quote), el('div', { class: 'text' }, '“' + d.quote + '”')),
  airing: d => el('div', { class: 'card' }, el('table', {}, el('tr', {}, ['Anime', 'Episode', 'Airs'].map(h => el('th', {}, h))), d.results.map(x => el('tr', {}, el('td', {}, el('a', { href: x.url, target: '_blank', rel: 'noopener' }, x.title)), el('td', {}, x.episode), el('td', {}, new Date(x.airs_at).toLocaleString()))))),
  trace: d => el('div', {}, d.results.length ? d.results.map(x => el('div', { class: 'card media' }, x.image ? el('img', { src: x.image, alt: '' }) : el('div'), el('div', {}, el('h2', {}, x.anime || 'Unknown'),
    el('div', { class: 'meta' }, `Episode ${x.episode ?? '?'}  ·  ${mins(x.from_sec)} - ${mins(x.to_sec)}  ·  ${(x.similarity * 100).toFixed(1)}% match`), x.preview ? el('video', { src: x.preview, controls: '', muted: '' }) : ''))) : el('div', { class: 'empty card' }, 'No match.')),
  dict: d => el('div', { class: 'card' },
    copyBar(d.word, (d.meanings || []).map(m => `${m.part_of_speech}: ` + m.definitions.map(x => x.definition).join(' / ')).join('\n')),
    el('h2', {}, d.word, ' ', el('span', { class: 'meta' }, d.phonetic || '')),
    d.audio ? el('audio', { src: d.audio, controls: '', style: 'width:100%;margin:6px 0 10px' }) : '',
    (d.meanings || []).map(m => el('div', { style: 'margin-bottom:12px' }, el('b', {}, m.part_of_speech || ''),
      el('ol', {}, m.definitions.slice(0, 6).map(x => el('li', {}, x.definition, x.example ? el('div', { class: 'meta' }, '“' + x.example + '”') : ''))),
      m.synonyms?.length ? el('div', { class: 'meta' }, 'Synonyms: ' + m.synonyms.slice(0, 10).join(', ')) : '')),
    d.related ? el('div', { class: 'meta' }, ['synonyms', 'antonyms', 'rhymes'].filter(k => d.related[k]?.length).map(k => `${k}: ${d.related[k].join(', ')}`).join('\n')) : ''),
  trivia: d => el('div', {}, d.questions.map((q, i) => el('div', { class: 'card' },
    el('div', { class: 'meta' }, `${i + 1}. ${q.category} · ${q.difficulty}`), el('div', { class: 'text' }, q.question),
    el('ul', {}, q.answers.map(a => el('li', {}, a))),
    el('details', {}, el('summary', {}, 'Show answer'), el('b', {}, q.correct_answer))))),
  song: d => el('div', {}, d.results.map(x => el('div', { class: 'card media' }, x.cover ? el('img', { src: x.cover, alt: '' }) : el('div'),
    el('div', {}, el('h2', {}, x.title), el('div', { class: 'meta' }, [x.artist, x.album, x.release_date, x.genre, mins(x.duration)].filter(Boolean).join('  ·  ')),
      x.preview ? el('audio', { src: x.preview, controls: '', style: 'width:100%;margin:8px 0' }) : '',
      el('div', {}, Object.entries(x.links || {}).filter(([, u]) => u).map(([n, u]) => el('a', { href: u, target: '_blank', rel: 'noopener', style: 'margin-right:12px' }, n)))))) ),
  time: d => el('div', { class: 'card' }, copyBar(d.timezone, d.local_time),
    el('h2', {}, d.time_12h, ' ', el('span', { class: 'meta' }, `${d.abbreviation} · ${d.utc_offset}${d.dst ? ' · daylight saving' : ''}`)),
    el('div', {}, [d.place?.name, d.place?.country].filter(Boolean).join(', ') || d.timezone), el('div', { class: 'meta' }, d.date),
    d.sun ? el('div', { class: 'meta', style: 'margin-top:8px' }, `Sunrise ${d.sun.sunrise.slice(11)} · Sunset ${d.sun.sunset.slice(11)} · Day ${d.sun.day_length}`) : ''),
  files: async () => {
    const d = await api('/v1/files');
    const box = el('div', { class: 'card' });
    const draw = items => { box.replaceChildren(items.length ? el('table', {}, el('tr', {}, ['Name', 'Size', 'Expires', ''].map(h => el('th', {}, h))), items.map(f => el('tr', {},
      el('td', {}, f.filename), el('td', {}, bytes(f.size)), el('td', {}, f.expires_at ? new Date(f.expires_at * 1000).toLocaleTimeString() : 'never'),
      el('td', {}, el('button', { class: 'sm', onclick: async () => { const { blob } = await api(f.download_url, { blob: true }); saveBlob(blob, f.filename); } }, 'Download'), ' ',
        el('button', { class: 'sm danger', onclick: async () => { await api('/v1/files/' + f.id, { method: 'DELETE' }); draw(items.filter(x => x.id !== f.id)); } }, 'Delete'))))) : el('div', { class: 'empty' }, 'No files yet. Upload one or run a download.')); };
    draw(d.files); return box;
  },

  sources: d => el('div', { class: 'card' },
    el('table', {}, el('tr', {}, ['Source', 'Status', 'Kinds', 'Licence'].map(h => el('th', {}, h))),
      (d.sources || []).map(x => el('tr', {},
        el('td', {}, el('b', {}, x.name)),
        el('td', {}, el('span', { class: 'pill' + (x.enabled ? '' : ' bad') }, x.enabled ? 'on' : (x.key ? 'needs ' + x.key : 'off'))),
        el('td', {}, (x.kinds || []).join(', ') || '-'),
        el('td', { class: 'meta' }, x.license || ''))))),
  freemedia: d => {
    const items = d.results || [];
    const one = m => {
      const q = el('div', { class: 'actions', style: 'margin-top:10px' });
      const meta = el('div', { class: 'meta' }, [m.source, m.kind, m.author, m.license, m.commercial_use ? 'commercial use OK' : 'non-commercial only'].filter(Boolean).join('  ·  '));
      const api = el('div', { class: 'meta mono', style: 'word-break:break-all' }, '/v1/free/download?id=' + m.id);
      [['medium', 'Get file'], ['small', 'Small'], ['tiny', 'Tiny']].forEach(([quality, label]) => {
        const b = el('button', { class: 'sm' }, label);
        b.addEventListener('click', () => grab('/v1/free/download?' + qs({ id: m.id, quality }), b, 'Saved ' + (m.title || m.id)));
        q.append(b);
      });
      if (m.page_url) q.append(el('a', { class: 'sm', href: m.page_url, target: '_blank', rel: 'noopener' }, 'Source page'));
      return el('div', { class: 'card media' },
        m.thumbnail ? el('img', { src: m.thumbnail, alt: '', referrerpolicy: 'no-referrer', loading: 'lazy' }) : el('div'),
        el('div', {}, el('h2', {}, m.title || m.id), meta,
          m.attribution ? el('div', { class: 'meta', style: 'font-style:italic' }, m.attribution) : '',
          q, api));
    };
    const head = items.length ? el('div', { class: 'meta', style: 'margin-bottom:10px' }, `${d.count} result${d.count === 1 ? '' : 's'}`) : null;
    const err = d.errors ? el('div', { class: 'card err' }, el('b', {}, 'Some sources failed'), JSON.stringify(d.errors)) : null;
    return el('div', {}, ...[err, head, ...items.map(one)].filter(Boolean),
      items.length ? '' : el('div', { class: 'empty card' }, 'Nothing found. Try a broader word or another source.'));
  },
  stock: d => {
    const items = d.results || [];
    const one = m => {
      const b = el('button', { class: 'sm' }, 'Download');
      b.addEventListener('click', () => grab('/v1/stock/download?' + qs({ id: m.id, quality: 'medium' }), b, 'Saved ' + m.id));
      return el('div', { class: 'card media' },
        m.thumbnail ? el('img', { src: m.thumbnail, alt: '', loading: 'lazy' }) : el('div'),
        el('div', {}, el('h2', {}, (m.tags || []).slice(0, 3).join(', ') || m.id),
          el('div', { class: 'meta' }, [m.kind, m.author, m.duration ? mins(m.duration) : (m.width ? m.width + '×' + m.height : ''), m.views != null ? Number(m.views).toLocaleString() + ' views' : ''].filter(Boolean).join('  ·  ')),
          m.qualities ? el('div', { class: 'meta' }, 'Qualities: ' + Object.keys(m.qualities).join(', ')) : '',
          el('div', { class: 'actions', style: 'margin-top:10px' }, b, m.page_url ? el('a', { class: 'sm', href: m.page_url, target: '_blank', rel: 'noopener' }, 'Pixabay') : ''),
          el('div', { class: 'meta' }, 'Pixabay licence: free for commercial use, attribution not required.')));
    };
    const head = items.length ? el('div', { class: 'meta', style: 'margin-bottom:10px' }, `${d.total} hits, showing ${items.length}`) : null;
    return el('div', {}, ...[head, ...items.map(one)].filter(Boolean),
      items.length ? '' : el('div', { class: 'empty card' }, 'Nothing found.'));
  },
  filecard: d => {
    const f = d.file || {};
    const ext = String(f.filename || '').split('.').pop().toLowerCase();
    const holder = el('div', { class: 'actions', style: 'margin:10px 0' }, el('div', { class: 'loading' }, el('i'), el('i'), el('i'), 'Fetching file…'));
    api(f.download_url, { blob: true }).then(({ blob }) => {
      const u = URL.createObjectURL(blob);
      const view = /^(mp4|webm|mov|ogv)$/.test(ext) ? el('video', { src: u, controls: '' })
        : /^(mp3|wav|ogg|oga|m4a|flac|opus)$/.test(ext) ? el('audio', { src: u, controls: '', style: 'width:100%' })
        : /^(jpg|jpeg|png|gif|webp|svg|tif|tiff)$/.test(ext) ? el('img', { src: u, alt: '', style: 'max-height:320px' }) : null;
      holder.replaceChildren(...[view, el('button', { class: 'go', onclick: () => saveBlob(blob, f.filename) }, `Save ${ext ? ext.toUpperCase() : 'file'} (${bytes(f.size)})`)].filter(Boolean));
    }).catch(e => holder.replaceChildren(el('div', { class: 'err' }, e.message)));
    return el('div', { class: 'card media' }, d.thumbnail ? el('img', { src: d.thumbnail, alt: '', referrerpolicy: 'no-referrer' }) : el('div'),
      el('div', {}, el('h2', {}, d.title || f.filename || d.id || 'File'),
        el('div', { class: 'meta' }, [d.source, d.kind, d.author, d.license].filter(Boolean).join('  ·  ')),
        d.attribution ? el('div', { class: 'meta', style: 'font-style:italic' }, d.attribution) : '',
        holder,
        el('div', { class: 'meta' }, `Link works for ${d.expires_in_minutes || 10} minutes.`),
        d.page_url ? el('a', { class: 'sm', href: d.page_url, target: '_blank', rel: 'noopener' }, 'Source page') : ''));
  },
  ytsearch: d => {
    const items = d.results || [];
    const one = m => {
      const id = m.id || (String(m.url || '').match(/[?&]v=([\w-]{11})/) || [])[1] || '';
      const th = (m.thumbnails && (m.thumbnails.high || m.thumbnails.medium || m.thumbnails.default)) || m.thumbnail;
      const dur = m.duration_seconds ? mins(m.duration_seconds) : (typeof m.duration === 'string' ? m.duration : '');
      const dl = el('button', { class: 'sm' }, 'Download MP3');
      if (id) dl.addEventListener('click', () => grab('/v1/media/ytmp3?' + qs({ url: 'https://www.youtube.com/watch?v=' + id }), dl, 'Saved MP3'));
      else dl.disabled = true;
      const fast = el('button', { class: 'sm' }, 'Fast (m4a)');
      if (id) fast.addEventListener('click', () => grab('/v1/media/ytmp3?' + qs({ url: 'https://www.youtube.com/watch?v=' + id, audio_format: 'm4a' }), fast, 'Saved m4a'));
      else fast.disabled = true;
      return el('div', { class: 'card media' }, th ? el('img', { src: th, alt: '', loading: 'lazy' }) : el('div'),
        el('div', {}, el('h2', {}, el('a', { href: m.url || ('https://www.youtube.com/watch?v=' + id), target: '_blank', rel: 'noopener' }, m.title || id || 'Untitled')),
          el('div', { class: 'meta' }, [m.channel, dur, m.views != null ? Number(m.views).toLocaleString() + ' views' : '', m.live ? 'live' : ''].filter(Boolean).join('  ·  ')),
          m.description ? el('p', {}, String(m.description).slice(0, 220)) : '',
          el('div', { class: 'actions', style: 'margin-top:10px' }, dl, fast,
            el('button', { class: 'sm', onclick: () => open('yt-video', { url: 'https://www.youtube.com/watch?v=' + id }) }, 'Details'))));
    };
    return el('div', {}, d.source === 'keyless' ? el('div', { class: 'card', style: 'border-color:var(--warn)' }, el('b', {}, 'Keyless route'), ' ', d.note || '') : '',
      items.length ? items.map(one) : el('div', { class: 'empty card' }, 'No results.'));
  },
  ytvideo: d => {
    const th = (d.thumbnails && (d.thumbnails.maxres || d.thumbnails.high)) || d.thumbnail;
    const stats = [d.channel || d.uploader, d.duration_string || (d.duration ? mins(d.duration) : (d.duration_seconds ? mins(d.duration_seconds) : '')),
      d.view_count != null ? Number(d.view_count).toLocaleString() + ' views' : '', d.like_count != null ? Number(d.like_count).toLocaleString() + ' likes' : '',
      d.upload_date].filter(Boolean).join('  ·  ');
    const heads = el('div', { class: 'actions', style: 'margin:10px 0' });
    [['audio', 'MP3'], ['audio', 'M4A (fast)'], ['video', 'MP4 360p']].forEach(([type, label]) => {
      const b = el('button', { class: 'sm' }, 'Download ' + label);
      b.addEventListener('click', () => grab('/v1/media/download?' + qs({ url: d.url || ('https://www.youtube.com/watch?v=' + d.id), type, quality: 360, audio_format: label.includes('M4A') ? 'm4a' : 'mp3' }), b, 'Saved ' + label));
      heads.append(b);
    });
    if (d.url) heads.append(el('a', { class: 'sm', href: d.url, target: '_blank', rel: 'noopener' }, 'Open on YouTube'));
    const fmts = (d.formats || []).filter(f => f.ext !== 'mhtml');
    return el('div', { class: 'card media' }, th ? el('img', { src: th, alt: '', loading: 'lazy' }) : el('div'),
      el('div', {}, el('h2', {}, d.title || d.id), el('div', { class: 'meta' }, stats),
        d.partial ? el('div', { class: 'meta', style: 'color:var(--warn)' }, d.partial_reason || 'Partial metadata (oEmbed only).') : '',
        d.heights?.length ? el('div', { class: 'meta' }, 'Video heights: ' + d.heights.map(h => h + 'p').join(', ')) : '',
        heads,
        d.description ? el('p', {}, String(d.description).slice(0, 400)) : '',
        fmts.length ? el('details', {}, el('summary', {}, `${fmts.length} formats`),
          el('table', {}, el('tr', {}, ['id', 'ext', 'kind', 'res', 'kbps', 'size'].map(h => el('th', {}, h))),
            fmts.slice(0, 40).map(f => el('tr', {}, el('td', { class: 'mono' }, f.format_id), el('td', {}, f.ext),
              el('td', {}, f.has_video && f.has_audio ? 'audio+video' : f.has_video ? 'video' : 'audio'),
              el('td', {}, f.height ? f.height + 'p' : (f.resolution || '-')),
              el('td', {}, f.abr || f.tbr || '-'), el('td', {}, f.filesize ? bytes(f.filesize) : '-'))))) : ''));
  },
  proxies: d => el('div', { class: 'card' },
    el('p', {}, d.configured ? `Egress IP pool: ${d.configured} configured, ${d.usable ?? 0} usable, ${d.blocked ?? 0} blocked by YouTube right now.` : (d.hint || 'No proxy configured.')),
    (d.results || []).length ? el('table', {}, el('tr', {}, ['Proxy IP', 'State', 'HTTP', 'ms'].map(h => el('th', {}, h))),
      d.results.map(r => el('tr', {}, el('td', { class: 'mono' }, r.proxy),
        el('td', {}, el('span', { class: 'pill' + (r.ok ? '' : ' bad') }, r.ok ? 'usable' : r.blocked ? '429 blocked' : 'dead')),
        el('td', {}, r.http ?? '-'), el('td', {}, r.ms ?? '-')))) : '',
    d.pool ? el('div', { class: 'meta', style: 'margin-top:12px' },
      `Healthy now: ${d.pool.healthy}/${d.pool.configured}` + (d.pool.provider_error ? ` · provider error: ${d.pool.provider_error}` : '')
      + (d.pool.source_url_set ? ` · list from YT_PROXY_URL, refreshed every ${d.pool.refresh_minutes} min` : '')) : '',
    el('div', { class: 'meta' }, 'A 429 benches that IP for YT_PROXY_COOLDOWN seconds and the next attempt rotates to another. Credentials are never shown.')),
  comments: d => el('div', {}, (d.comments || []).length ? d.comments.map(c => el('div', { class: 'card' },
    el('div', { class: 'meta' }, [c.author, c.likes != null ? c.likes + ' likes' : '', c.replies ? c.replies + ' replies' : ''].filter(Boolean).join('  ·  ')),
    el('div', { class: 'text' }, c.text || ''))) : el('div', { class: 'empty card' }, 'No comments.')),
  tracks: d => {
    const items = d.results || d.tracks || d.artists || d.albums || (d.id ? [d] : []);
    const one = m => {
      const cover = m.cover || m.image;
      const sub = [m.artist || m.name, m.album, m.release_date, m.duration_seconds ? mins(m.duration_seconds) : '',
        m.fans != null ? Number(m.fans).toLocaleString() + ' fans' : '', m.tracks ? m.tracks + ' tracks' : '',
        m.genre].filter(Boolean).join('  ·  ');
      return el('div', { class: 'card media' }, cover ? el('img', { src: cover, alt: '', loading: 'lazy', referrerpolicy: 'no-referrer' }) : el('div'),
        el('div', {}, el('h2', {}, m.title || m.name || m.id), el('div', { class: 'meta' }, sub),
          m.genres?.length ? el('div', { class: 'meta' }, m.genres.join(', ')) : '',
          m.preview_url ? el('audio', { src: m.preview_url, controls: '', preload: 'none', style: 'width:100%;margin:8px 0' }) : '',
          el('div', { class: 'actions' }, [['Track', 'mi-track', m.id], ['Artist', 'mi-artist', m.artist_id], ['Album', 'mi-album', m.album_id]]
            .filter(([, , id]) => id).map(([label, tool, id]) => el('button', { class: 'sm', onclick: () => open(tool, { id }) }, label)),
            m.url ? el('a', { class: 'sm', href: m.url, target: '_blank', rel: 'noopener' }, 'Open') : ''),
          el('div', { class: 'meta mono' }, m.id)));
    };
    return el('div', {}, d.errors ? el('div', { class: 'card err' }, el('b', {}, 'Some sources failed'), JSON.stringify(d.errors)) : '',
      items.length ? items.map(one) : el('div', { class: 'empty card' }, 'Nothing found.'));
  },
  album: d => el('div', { class: 'card media' }, d.cover ? el('img', { src: d.cover, alt: '', referrerpolicy: 'no-referrer' }) : el('div'),
    el('div', {}, el('h2', {}, d.title || d.id),
      el('div', { class: 'meta' }, [d.artist, d.release_date, d.label, d.tracks ? d.tracks + ' tracks' : '', d.record_type].filter(Boolean).join('  ·  ')),
      d.genres?.length ? el('div', { class: 'meta' }, d.genres.join(', ')) : '',
      el('ol', { style: 'margin:12px 0 0;padding-left:20px' }, (d.track_list || []).map(t => el('li', {},
        el('b', {}, t.title || ''), ' ', el('span', { class: 'meta' }, t.duration_seconds ? mins(t.duration_seconds) : '')))))),
  engines: d => el('div', { class: 'card' },
    el('p', { class: 'lede' }, d.works_without_keys ? 'Downloads run on the self-hosted yt-dlp engine. Every paid or third-party engine below is optional.' : ''),
    el('table', {}, el('tr', {}, ['Engine', 'State', 'What it is'].map(h => el('th', {}, h))),
      Object.entries(d.engines || {}).map(([name, e]) => el('tr', {},
        el('td', {}, el('b', {}, name)),
        el('td', {}, el('span', { class: 'pill' + (e.ready ? '' : ' bad') }, e.ready ? 'ready' : 'off')),
        el('td', { class: 'meta' }, (e.self_hosted ? 'self-hosted · ' : (e.paid ? 'paid, optional · ' : '')) + (e.note || ''))))),
    el('h4', {}, 'Backend order now'), el('div', { class: 'meta mono' }, (d.backend_order || []).join('  →  ')),
    d.proxy_pool ? el('h4', {}, 'Egress IP pool') : '',
    d.proxy_pool ? el('div', { class: 'meta' }, `${d.proxy_pool.healthy}/${d.proxy_pool.configured} healthy`
      + (d.proxy_pool.source_url_set ? ` · rotating list from YT_PROXY_URL (every ${d.proxy_pool.refresh_minutes} min)` : '')
      + (d.proxy_pool.configured ? '' : ' · none configured: downloads use the server IP, which is what YouTube 429s')) : '',
    d.backend_last_error && Object.keys(d.backend_last_error).length ? el('pre', { class: 'json' }, JSON.stringify(d.backend_last_error, null, 2)) : ''),

  transcript: d => {
    const body = d.format === 'json' ? JSON.stringify(d.transcript, null, 2) : d.transcript;
    const name = `${d.id}.${d.format === 'text' ? 'txt' : d.format}`;
    const bar = el('div', { class: 'bar' },
      el('span', {}, `${d.lang || '?'} · ${d.type}${d.auto ? ' (auto)' : ''} · ${d.cues} cues · ${mins(d.duration_seconds)}`),
      el('button', { class: 'sm', onclick: () => saveBlob(new Blob([body], { type: 'text/plain' }), name) }, 'Save ' + d.format.toUpperCase()));
    ['srt', 'vtt', 'text', 'json'].forEach(f => {
      if (f === d.format) return;
      const b = el('button', { class: 'sm' }, 'As ' + f.toUpperCase());
      b.addEventListener('click', async () => {
        b.disabled = true;
        try { const j = await api('/v1/yt/transcript?' + qs({ id: d.id, format: f, lang: d.lang })); renderNode(j); }
        catch (e) { toast(e.message); } finally { b.disabled = false; }
      });
      bar.append(b);
    });
    const box = el('div', { class: 'card' });
    const renderNode = j => {
      const text = j.format === 'json' ? JSON.stringify(j.transcript, null, 2) : j.transcript;
      box.replaceChildren(bar, copyBar('Copy', text), el('pre', { class: 'json', style: 'white-space:pre-wrap;max-height:520px;overflow:auto' }, text));
    };
    renderNode(d);
    return box;
  },
  chapters: d => el('div', { class: 'card' }, el('h2', {}, d.title || d.id),
    d.count ? el('ol', { style: 'margin:12px 0 0;padding-left:20px' }, d.chapters.map(c =>
      el('li', {}, el('a', { href: c.url, target: '_blank', rel: 'noopener' }, c.title || 'untitled'), ' ',
        el('span', { class: 'meta' }, `${mins(Math.round(Number(c.start_time) || 0))}${c.end_time ? ' – ' + mins(Math.round(Number(c.end_time))) : ''}`))))
      : el('div', { class: 'empty' }, 'This video has no chapters.')),
  thumbs: d => el('div', { class: 'card' },
    el('p', { class: 'meta' }, 'Click a size to download it straight from YouTube.'),
    el('div', { class: 'swatches' }, Object.entries(d.sizes).map(([name, v]) =>
      el('a', { href: v.url, onclick: e => { e.preventDefault(); window.open(v.url.replace('i.ytimg.com/vi', 'i.ytimg.com/vi'), '_blank'); } },
        el('div', { style: 'width:150px' }, el('img', { src: v.url, alt: name, loading: 'lazy', style: 'width:150px;border-radius:8px' }),
          el('div', { class: 'meta' }, name, ' · ', v.resolution)))))),
  suggestions: d => {
    const chips = (d.suggestions || []).map(x =>
      el('button', { type: 'button', onclick: () => open('yt-search', { query: x }) }, x));
    return el('div', { class: 'card' },
      el('div', { class: 'meta' }, `${d.count} suggestions for \u201c${d.query}\u201d`),
      el('div', { class: 'quick', style: 'margin-top:10px' }, chips));
  },
};
function copyBar(label, text) { return el('div', { class: 'bar' }, el('span', {}, label), el('button', { class: 'sm', onclick: e => { navigator.clipboard.writeText(text); e.target.textContent = 'Copied'; setTimeout(() => e.target.textContent = 'Copy', 1500); } }, 'Copy')); }

/* ---------- tool definitions ---------- */
const URL_F = (ph = 'https://…') => ({ k: 'url', label: 'Page URL', ph });
const T = (k, label, o = {}) => ({ k, label, type: 'text', ...o });
const S = (k, label, opts, o = {}) => ({ k, label, type: 'select', opts, ...o });
const Q = [['360', '360p'], ['480', '480p'], ['720', '720p (HD)'], ['1080', '1080p (Full HD)']];
const IMG = f => async v => {
  const j = { url: v.url, format: v.format, quality: +v.quality || 85 };
  if (v.op === 'resize') Object.assign(j, { width: +v.width || null, height: +v.height || null, fit: v.fit });
  if (v.op === 'blur') j.level = +v.level || 10;
  if (v.op === 'circle') j.size = +v.size || 512;
  if (v.op === 'pixelate') j.size = +v.pix || 16;
  if (v.op === 'upscale') j.scale = +v.scale || 2;
  if (v.op === 'meme') Object.assign(j, { top: v.top, bottom: v.bottom });
  if (v.op === 'ascii') { const d = await api('/v1/image/ascii', { method: 'POST', json: { url: v.url, width: +v.awidth || 80 } }); return { kind: 'ascii', data: d }; }
  const r = await api(f(v), { method: 'POST', json: j, blob: true });
  return { kind: 'image', data: { blob: r.blob, name: 'ladybug-image.' + (v.format || 'png') } };
};
const post = (path, map = v => v, kind = 'json') => async v => ({ kind, data: await api(path, { method: 'POST', json: map(v) }) });
const get = (path, kind = 'json') => async v => ({ kind, data: await api(path + '?' + qs(v)) });

const CARD = kind => ({ g: 'Cards', id: kind, name: kind === 'welcome' ? 'Welcome card' : 'Goodbye card', desc: `A Ladybug Crafting ${kind} image for your group. Add the member’s photo link, name and group.`, submit: 'Create card',
  fields: [T('username', 'Username', { def: kind === 'welcome' ? 'New Member' : 'Old Friend' }), T('avatar', 'Profile picture URL (optional)', { ph: 'https://…/avatar.jpg' }), T('group', 'Group name', { ph: 'Ladybug Crafting HQ' }), { k: 'count', label: 'Member number', type: 'number' },
    T('message', 'Custom message (optional)'), T('background', 'Background image URL (optional)'), S('theme', 'Theme', ['ladybug', 'dark', 'light', 'sakura', 'ocean', 'forest'].map(x => [x, x])), S('format', 'Output', [['png', 'PNG'], ['jpeg', 'JPEG'], ['webp', 'WebP']]), S('brand', 'Ladybug Crafting footer', [['true', 'Show'], ['false', 'Hide']])],
  run: async v => { const j = { username: v.username || 'Member', avatar: v.avatar || null, group: v.group || null, count: +v.count || null, message: v.message || null, background: v.background || null, theme: v.theme, format: v.format, brand: v.brand !== 'false' };
    const r = await api('/v1/' + kind, { method: 'POST', json: j, blob: true }); return { kind: 'image', data: { blob: r.blob, name: `${kind}.${v.format}` } }; } });

const TOOLS = [
  { g: 'Media', id: 'dl', name: 'Download audio or video', desc: 'Paste a YouTube, TikTok, Instagram, Facebook, X, SoundCloud or Vimeo link. Get an MP3 or MP4 you can play and save.',
    fields: [T('url', 'Link', { ph: 'https://www.youtube.com/watch?v=…' }), S('type', 'Format', [['audio', 'Audio'], ['video', 'MP4 video']]),
      S('audio_format', 'Audio file', [['mp3', 'MP3 · plays everywhere'], ['m4a', 'M4A · no re-encode, ~2x faster']], { show: v => v.type === 'audio' }),
      S('quality', 'Video quality', Q, { def: '720', show: v => v.type === 'video' })], submit: 'Download',
    run: async v => ({ kind: 'media', data: await api('/v1/media/download?' + qs({ url: v.url, type: v.type, quality: v.quality, audio_format: v.audio_format })) }) },
  { g: 'Media', id: 'info', name: 'Video info', desc: 'Title, length, thumbnail and available qualities without downloading.', fields: [T('url', 'Link')], submit: 'Get info', run: get('/v1/media/info', 'info') },


  /* ---- free media (NASA, Wikimedia Commons, Internet Archive, Pexels) ---- */
  { g: 'Free media', id: 'free-sources', name: 'Free media sources', desc: 'Which public media libraries are switched on, what kinds of file they serve and under which licence.', fields: [], submit: 'Show sources', run: get('/v1/free/sources', 'sources') },
  { g: 'Free media', id: 'free-search', name: 'Search free media', desc: 'Images, video and audio from NASA, Wikimedia Commons, Internet Archive and Pexels. Keyless, with the licence and attribution line on every result.',
    fields: [T('q', 'What are you looking for', { def: 'moon', ph: 'aurora, cathedral, 1960s car' }),
      S('source', 'Library', [['all', 'All'], ['nasa', 'NASA'], ['commons', 'Wikimedia Commons'], ['archive', 'Internet Archive'], ['pexels', 'Pexels (needs key)']]),
      S('kind', 'Type', [['image', 'Images'], ['video', 'Video'], ['audio', 'Audio']]),
      S('commercial_only', 'Licence', [['', 'Any open licence'], ['true', 'Commercial use allowed']]),
      { k: 'limit', label: 'Results per library', type: 'number', def: 8 }],
    submit: 'Search', run: get('/v1/free/search', 'freemedia') },
  { g: 'Free media', id: 'free-dl', name: 'Download a free file', desc: 'Download by id, for example nasa:PIA12235 or commons:File:Cat.jpg. Big videos return 413: pick a smaller quality.', fields: [T('id', 'Media id', { ph: 'nasa:PIA12235' }), S('quality', 'Quality', [['medium', 'Medium'], ['small', 'Small'], ['tiny', 'Tiny'], ['large', 'Large']])], submit: 'Get file', run: get('/v1/free/download', 'filecard') },
  { g: 'Free media', id: 'stock-search', name: 'Pixabay stock', desc: 'Stock video and photos from the official Pixabay API. Free for commercial use, no attribution needed. Needs a free PIXABAY_API_KEY.',
    fields: [T('q', 'Search', { def: 'ocean', ph: 'ocean, coffee, city night' }), S('kind', 'Type', [['video', 'Video'], ['image', 'Images']]), S('order', 'Sort', [['popular', 'Popular'], ['latest', 'Latest']]), { k: 'per_page', label: 'Results', type: 'number', def: 12 }], submit: 'Search', run: get('/v1/stock/search', 'stock') },

  /* ---- YouTube: works with no VDA key and no Google key ---- */
  { g: 'YouTube', id: 'yt-search', name: 'Search YouTube', desc: 'Search by name. Runs on the self-hosted engine, so it works without a VDA key or a Google API key.',
    fields: [T('query', 'Search', { def: 'lofi hip hop', ph: 'lofi hip hop' }), { k: 'limit', label: 'Results', type: 'number', def: 5 }], submit: 'Search', run: get('/v1/yt/search', 'ytsearch') },
  { g: 'YouTube', id: 'yt-play', name: 'Download by name', desc: 'Search and download the first match as a small MP3 or MP4. If a result is blocked or removed, the next one is tried automatically.',
    fields: [T('query', 'Search', { ph: 'song name or artist' }), S('type', 'Format', [['audio', 'Audio'], ['video', 'MP4 video']]),
      S('audio_format', 'Audio file', [['mp3', 'MP3 · plays everywhere'], ['m4a', 'M4A · no re-encode, ~2x faster']], { show: v => v.type === 'audio' }),
      S('quality', 'Video quality', Q, { def: '360', show: v => v.type === 'video' }), { k: 'index', label: 'Which result', type: 'number', def: 1 }],
    submit: 'Download', run: async v => ({ kind: 'media', data: await api('/v1/yt/play?' + qs({ query: v.query, type: v.type, quality: v.quality, index: v.index, audio_format: v.audio_format })) }) },
  { g: 'YouTube', id: 'yt-video', name: 'Video details', desc: 'Title, channel, stats, chapters and every format, with MP3 / MP4 download buttons.',
    fields: [T('url', 'Link or 11-character id', { ph: 'https://www.youtube.com/watch?v=…' })], submit: 'Get details', run: get('/v1/yt/video', 'ytvideo') },
  { g: 'YouTube', id: 'yt-formats', name: 'Available formats', desc: 'Every audio and video stream for a video, plus the best pick of each.', fields: [T('id', 'Video id', { ph: 'dQw4w9WgXcQ' })], submit: 'List formats', run: get('/v1/yt/formats', 'ytvideo') },
  { g: 'YouTube', id: 'yt-api-search', name: 'Official API search', desc: 'The same search with the official YouTube Data API result shape. Works without a key too (keyless route); a key adds exact counts and channel/playlist search.',
    fields: [T('q', 'Search', { def: 'aurora borealis' }), S('type', 'Type', [['video', 'Videos'], ['channel', 'Channels (needs key)'], ['playlist', 'Playlists (needs key)']]), { k: 'max', label: 'Results', type: 'number', def: 10 }], submit: 'Search', run: get('/v1/youtube/search', 'ytsearch') },
  { g: 'YouTube', id: 'yt-api-video', name: 'Official API video', desc: 'Video metadata in the official videos.list shape. Keyless works too, with fewer fields.', fields: [T('id', 'Video id', { ph: 'dQw4w9WgXcQ' })], submit: 'Get video', run: get('/v1/youtube/video', 'ytvideo') },
  { g: 'YouTube', id: 'yt-api-comments', name: 'Comments (official API)', desc: 'Top comments through the official YouTube Data API. Needs YOUTUBE_API_KEY; the keyless version is "Comments".', fields: [T('id', 'Video id', { ph: 'dQw4w9WgXcQ' }), { k: 'max', label: 'How many', type: 'number', def: 20 }], submit: 'Get comments', run: get('/v1/youtube/comments', 'comments') },
  { g: 'YouTube', id: 'yt-quota', name: 'API quota', desc: 'Official API units spent today, or a note that the keyless route is in use.', fields: [], submit: 'Check quota', run: get('/v1/youtube/quota') },


  { g: 'Images', id: 'img-dl', name: 'Download an image', desc: 'Give it any image URL: it is fetched, re-encoded (png/jpeg/webp) and stored. Optional max width, so you do not ship a 4 MB photo.',
    fields: [T('url', 'Image URL', { ph: 'https://…/photo.jpg' }), S('format', 'Output', [['png', 'PNG'], ['jpeg', 'JPEG (smallest for photos)'], ['webp', 'WebP']]),
      { k: 'max_width', label: 'Max width (px)', type: 'number', def: 2048 }, { k: 'quality', label: 'Quality', type: 'number', def: 85 }],
    submit: 'Download', run: post('/v1/image/fetch', v => ({ url: v.url, format: v.format, max_width: +v.max_width || null, quality: +v.quality || 85 }), 'filecard') },
  { g: 'Images', id: 'img-intel', name: 'Image intelligence', desc: 'Check a photo before you publish it: quality score, blur, exposure, saturation, dominant colors, or a safe-for-work check. Upload a file or paste a direct image link.',
    fields: [S('tool', 'What to check', [['analyze', 'Full report'], ['quality', 'Quality score'], ['blur', 'Blur / sharpness'], ['exposure', 'Exposure (too dark / bright)'], ['saturation', 'Saturation'], ['colors', 'Dominant colors'], ['moderate', 'Safe-for-work check']]),
      { k: 'file', label: 'Photo (upload)', type: 'file' }, T('url', 'Or direct image link', { ph: 'https://example.com/photo.jpg' }),
      { k: 'count', label: 'Colors', type: 'number', def: 5, show: v => v.tool === 'colors' }],
    submit: 'Check image', run: async v => {
      if (!v.file && !v.url) throw new Error('Upload a photo or paste a direct image link first.');
      let d;
      if (v.file) { const f = new FormData(); f.append('file', v.file); if (v.tool === 'colors' && v.count) f.append('colors', String(v.count)); d = await api('/v1/image/intel/' + v.tool + '/upload', { method: 'POST', form: f }); }
      else d = await api('/v1/image/intel/' + v.tool, { method: 'POST', json: { url: v.url, ...(v.tool === 'colors' && v.count ? { colors: +v.count } : {}) } });
      return { kind: 'imgintel', data: d };
    } },
  { g: 'Images', id: 'img-batch', name: 'Download many images (ZIP)', desc: 'Up to 10 image URLs in one request, resized and returned as a single .zip.',
    fields: [{ k: 'urls', label: 'Image URLs (one per line)', type: 'textarea', ph: 'https://…/1.jpg\nhttps://…/2.jpg' },
      S('format', 'Output', [['png', 'PNG'], ['jpeg', 'JPEG'], ['webp', 'WebP']]), { k: 'max_width', label: 'Max width (px)', type: 'number', def: 2048 }],
    submit: 'Download all', run: post('/v1/image/batch', v => ({ urls: v.urls.split('\n').map(x => x.trim()).filter(Boolean), format: v.format, max_width: +v.max_width || null }), 'filecard') },
  { g: 'Images', id: 'img-favicon', name: 'Site icon', desc: 'Download any site’s favicon, normalised to a square PNG of the size you pick.',
    fields: [T('domain', 'Domain', { def: 'github.com', ph: 'github.com' }), { k: 'size', label: 'Size (px)', type: 'number', def: 64 }], submit: 'Get icon', run: get('/v1/image/favicon', 'filecard') },
  { g: 'Images', id: 'img-search', name: 'Image search (all sources)', desc: 'One search across NASA, Wikimedia Commons, Internet Archive, Pexels and Pixabay. Every hit comes with the exact save call.',
    fields: [T('q', 'Search', { def: 'coffee', ph: 'coffee, nebula, mountains' }), S('source', 'Source', [['all', 'All sources'], ['pexels', 'Pexels'], ['pixabay', 'Pixabay'], ['nasa', 'NASA'], ['commons', 'Wikimedia Commons'], ['archive', 'Internet Archive']]), { k: 'limit', label: 'Results', type: 'number', def: 12 }],
    submit: 'Search', run: get('/v1/image/search', 'freemedia') },

  { g: 'YouTube', id: 'yt-download', name: 'Download (with subtitles)', desc: 'Explicit download endpoint: audio or video, and optionally the captions as a separate .srt next to it.',
    fields: [T('id', 'Video link or id', { ph: 'https://youtu.be/…' }), S('type', 'Format', [['audio', 'Audio'], ['video', 'MP4 video']]),
      S('audio_format', 'Audio file', [['m4a', 'M4A (no re-encode)'], ['mp3', 'MP3']], { show: v => v.type === 'audio' }),
      S('quality', 'Video quality', Q, { def: '360', show: v => v.type === 'video' }),
      S('subtitles', 'Subtitles', [['false', 'No'], ['true', 'Also return .srt']])],
    submit: 'Download', run: get('/v1/yt/download', 'media') },
  { g: 'YouTube', id: 'yt-batch', name: 'Batch download (ZIP)', desc: 'Up to 5 videos in one request, returned as a single .zip. If the archive would be too big, the files come back individually instead.',
    fields: [{ k: 'urls', label: 'Links (one per line)', type: 'textarea', ph: 'https://youtu.be/…\nhttps://youtu.be/…' },
      S('type', 'Format', [['audio', 'Audio'], ['video', 'MP4 video']]), S('audio_format', 'Audio file', [['m4a', 'M4A (fast)'], ['mp3', 'MP3']], { show: v => v.type === 'audio' }),
      S('quality', 'Video quality', Q, { def: '360', show: v => v.type === 'video' })],
    submit: 'Download batch', run: post('/v1/yt/batch', v => ({ urls: v.urls.split('\n').map(x => x.trim()).filter(Boolean), type: v.type, quality: +v.quality || 360, audio_format: v.audio_format || 'm4a', zip: true }), 'filecard') },
  { g: 'YouTube', id: 'yt-playlist-dl', name: 'Playlist download (ZIP)', desc: 'Download the first few videos of a playlist as one .zip. Capped on purpose: it is a real download per video.',
    fields: [T('id', 'Playlist URL or id', { ph: 'https://www.youtube.com/playlist?list=…' }), { k: 'max', label: 'How many (max 5)', type: 'number', def: 3 },
      S('type', 'Format', [['audio', 'Audio'], ['video', 'MP4 video']]), S('audio_format', 'Audio file', [['m4a', 'M4A (fast)'], ['mp3', 'MP3']], { show: v => v.type === 'audio' })],
    submit: 'Download playlist', run: get('/v1/yt/playlist/download', 'filecard') },
  { g: 'YouTube', id: 'yt-transcript', name: 'Transcript / captions', desc: 'Full captions as plain text, SRT, WEBVTT or timed JSON. Manual tracks first, then YouTube auto-captions. No Google key.',
    fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' }), S('format', 'Format', [['text', 'Plain text'], ['srt', 'SRT subtitles'], ['vtt', 'WEBVTT'], ['json', 'Timed JSON']]),
      T('lang', 'Language (blank = auto)', { ph: 'en, hu, es' }), S('auto', 'Auto-captions', [['true', 'Allow'], ['false', 'Manual tracks only']])],
    submit: 'Get transcript', run: get('/v1/yt/transcript', 'transcript') },
  { g: 'YouTube', id: 'yt-chapters', name: 'Chapters', desc: 'Chapter titles with jump links, when the uploader added them.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' })], submit: 'Get chapters', run: get('/v1/yt/chapters', 'chapters') },
  { g: 'YouTube', id: 'yt-thumbs', name: 'Thumbnails', desc: 'Every thumbnail size for a video, no network call: default, medium, high, standard, hq720, maxres.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' })], submit: 'Show sizes', run: get('/v1/yt/thumbnail', 'thumbs') },
  { g: 'YouTube', id: 'yt-suggest', name: 'Search suggestions', desc: 'YouTube autocomplete for a query — handy for picking what to search or download.', fields: [T('q', 'Start typing', { ph: 'lofi hip' }), T('hl', 'Language', { def: 'en' })], submit: 'Suggest', run: get('/v1/yt/suggest', 'suggestions') },
  { g: 'YouTube', id: 'yt-related', name: 'Related videos', desc: 'What YouTube recommends next to a video, parsed from its InnerTube feed.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' }), { k: 'limit', label: 'How many', type: 'number', def: 12 }], submit: 'Find related', run: get('/v1/yt/related', 'ytsearch') },
  { g: 'YouTube', id: 'yt-comments', name: 'Comments', desc: 'Top comments in about a second (two InnerTube requests, no Google key).', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' }), { k: 'max', label: 'How many', type: 'number', def: 20 }], submit: 'Get comments', run: get('/v1/yt/comments', 'comments') },
  { g: 'YouTube', id: 'yt-channel', name: 'Channel videos', desc: 'Latest uploads of a channel (flat listing: one request, no per-video extraction).', fields: [T('handle', 'Handle', { ph: '@NASA' }), S('tab', 'Tab', [['videos', 'Videos'], ['shorts', 'Shorts'], ['streams', 'Live']]), { k: 'max', label: 'How many', type: 'number', def: 20 }], submit: 'List videos', run: get('/v1/yt/channel', 'ytsearch') },
  { g: 'YouTube', id: 'yt-playlist', name: 'Playlist videos', desc: 'Every video in a playlist, with durations. Accepts a playlist URL or id.', fields: [T('url', 'Playlist URL or id', { ph: 'https://www.youtube.com/playlist?list=…' }), { k: 'max', label: 'How many', type: 'number', def: 50 }], submit: 'List playlist', run: get('/v1/yt/playlist', 'ytsearch') },
  { g: 'YouTube', id: 'yt-proxy', name: 'Egress IPs (proxy pool)', desc: 'Which egress IPs are usable right now and which YouTube has 429-blocked. Add YT_PROXY or YT_PROXY_URL to rotate IPs so one ban does not stop every download.',
    fields: [], submit: 'Test IPs', run: get('/v1/media/proxy-test', 'proxies') },
  { g: 'YouTube', id: 'yt-engines', name: 'Download engines', desc: 'What is available right now: self-hosted yt-dlp, the PO-token provider, Cobalt, Vid Kraken, VDA, YouTube Scraper API, Supadata, KnightBot and the official API. Shows the order the API will try.',
    fields: [], submit: 'Check engines', run: get('/v1/media/status', 'engines') },

  { g: 'YouTube', id: 'sd-video', name: 'Video details (Supadata)', desc: 'Title, description, duration, channel, views, likes, tags and transcript languages from Supadata. Works even when YouTube blocks this server. Needs SUPADATA_API_KEY.',
    fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' })], submit: 'Get details', run: get('/v1/supadata/video') },
  { g: 'YouTube', id: 'sd-search', name: 'Search with filters (Supadata)', desc: 'Videos, channels and playlists with date, length and sort filters. Needs SUPADATA_API_KEY.',
    fields: [T('query', 'Search', { ph: 'lofi hip hop' }), S('type', 'Type', [['all', 'All'], ['video', 'Videos'], ['channel', 'Channels'], ['playlist', 'Playlists']]),
      S('sort_by', 'Sort', [['relevance', 'Relevance'], ['date', 'Newest'], ['views', 'Views'], ['rating', 'Rating']]), { k: 'limit', label: 'How many', type: 'number', def: 10 }],
    submit: 'Search', run: get('/v1/supadata/search') },
  { g: 'YouTube', id: 'sd-transcript', name: 'Transcript, any platform (Supadata)', desc: 'Transcript of a YouTube, TikTok, Instagram, X or Facebook video. mode=generate uses AI speech-to-text when there are no captions.',
    fields: [T('url', 'Video URL', { ph: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' }), T('lang', 'Language (blank = first available)', { ph: 'en' }),
      S('mode', 'Mode', [['auto', 'Auto'], ['native', 'Existing captions only'], ['generate', 'AI speech-to-text']])],
    submit: 'Get transcript', run: get('/v1/supadata/transcript') },
  { g: 'YouTube', id: 'vk-link', name: 'Download link (Vid Kraken)', desc: 'Direct CDN link for a YouTube video or its audio from the hosted Vid Kraken API; nothing is stored on this server. Needs VIDKRAKEN_API_KEY.',
    fields: [T('url', 'YouTube link', { ph: 'https://youtu.be/dQw4w9WgXcQ' }), S('format', 'Format', [['audio-mp3', 'MP3 (320 kbps)'], ['audio', 'Best audio (M4A/WebM)'], ['audio-aac', 'AAC'], ['360', 'MP4 360p'], ['480', 'MP4 480p'], ['720', 'MP4 720p'], ['1080', 'MP4 1080p']])],
    submit: 'Get link', run: get('/v1/vidkraken/link') },
  { g: 'YouTube', id: 'sd-status', name: 'Supadata and Vid Kraken status', desc: 'Key pools, plan and remaining credits or bandwidth. Never shows a key.',
    fields: [], submit: 'Check', run: async () => ({ kind: 'json', data: { supadata: await api('/v1/supadata/status'), vidkraken: await api('/v1/vidkraken/status') } }) },

  /* ---- music metadata (Deezer + iTunes, keyless) ---- */
  { g: 'Music info', id: 'mi-search', name: 'Music metadata search', desc: 'Tracks, artists and albums from Deezer and iTunes: cover art, release date, 30-second preview and store links. No key needed.',
    fields: [T('q', 'Song, artist or album', { def: 'daft punk', ph: 'blinding lights' }), S('type', 'Search for', [['track', 'Tracks'], ['artist', 'Artists'], ['album', 'Albums']]), S('source', 'Source', [['all', 'Deezer + iTunes'], ['deezer', 'Deezer'], ['itunes', 'iTunes']]), { k: 'limit', label: 'Results', type: 'number', def: 10 }], submit: 'Search', run: get('/v1/music-info/search', 'tracks') },
  { g: 'Music info', id: 'mi-track', name: 'Track details', desc: 'One track by id, for example deezer:3135556 or itunes:1440857781.', fields: [T('id', 'Track id', { ph: 'deezer:3135556' })], submit: 'Get track', run: get('/v1/music-info/track', 'tracks') },
  { g: 'Music info', id: 'mi-artist', name: 'Artist profile', desc: 'Image, fan count and album count for an artist id.', fields: [T('id', 'Artist id', { ph: 'deezer:27' })], submit: 'Get artist', run: get('/v1/music-info/artist', 'tracks') },
  { g: 'Music info', id: 'mi-artist-top', name: 'Top tracks', desc: 'The most popular tracks of an artist.', fields: [T('id', 'Artist id', { ph: 'deezer:27' }), { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Get top tracks', run: get('/v1/music-info/artist/top', 'tracks') },
  { g: 'Music info', id: 'mi-album', name: 'Album and track list', desc: 'Album details plus every track on it.', fields: [T('id', 'Album id', { ph: 'deezer:302127' })], submit: 'Get album', run: get('/v1/music-info/album', 'album') },
  { g: 'Music info', id: 'mi-similar', name: 'Similar artists', desc: 'Deezer ids only.', fields: [T('id', 'Artist id', { ph: 'deezer:27' })], submit: 'Find similar', run: get('/v1/music-info/artist/similar', 'tracks') },
  { g: 'Music info', id: 'mi-charts', name: 'Charts', desc: 'Current Deezer charts: tracks, albums and artists.', fields: [{ k: 'limit', label: 'How many', type: 'number', def: 20 }, { k: 'genre', label: 'Genre id (0 = all)', type: 'number', def: 0 }], submit: 'Get charts', run: get('/v1/music-info/charts', 'tracks') },

  { g: 'Music', id: 'm-search', name: 'Free music search', desc: 'Search openly licensed music (Internet Archive, ccMixter, Openverse, Audius CC tracks). Preview, download, and copy the attribution line.',
    fields: [T('q', 'Song, artist or mood', { ph: 'ambient piano' }), S('source', 'Source', [['all', 'All sources'], ['archive', 'Internet Archive'], ['ccmixter', 'ccMixter'], ['openverse', 'Openverse'], ['audius', 'Audius (CC)']]), S('commercial_only', 'Licence', [['false', 'Any open licence'], ['true', 'Commercial use allowed']]), { k: 'limit', label: 'Results per source', type: 'number', def: 5 }], submit: 'Search', run: get('/v1/music/search', 'music') },
  { g: 'Music', id: 'm-trend', name: 'Trending free music', desc: 'Popular Creative Commons tracks on Audius right now.', fields: [{ k: 'limit', label: 'Results', type: 'number', def: 10 }], submit: 'Show', run: get('/v1/music/trending', 'music') },
  { g: 'Music', id: 'm-dl', name: 'Download by ID', desc: 'Use an ID from the search, like archive:confluence-1 or ccmixter:22364.', fields: [T('id', 'Track ID', { ph: 'ccmixter:22364' })], submit: 'Download',
    run: async v => ({ kind: 'musicfile', data: await api('/v1/music/download?' + qs({ id: v.id })) }) },
  { g: 'Music', id: 'm-sources', name: 'Music sources', desc: 'The free music catalogues that are searched and their licences.', fields: [], submit: 'Show sources', run: get('/v1/music/sources') },
  { g: 'Music', id: 'm-info', name: 'Track details', desc: 'Licence, attribution and files for one track ID from the search.', fields: [T('id', 'Track ID', { ph: 'ccmixter:22364' })], submit: 'Get details', run: get('/v1/music/info') },

  { g: 'Scrape', id: 'page', name: 'Scrape a page', desc: 'Title, meta tags, headings, links, images, structured data and clean text from any public page.', fields: [URL_F()], submit: 'Scrape', run: post('/v1/scrape/page') },
  { g: 'Scrape', id: 'product', name: 'Product data', desc: 'Name, price, currency, stock and rating from a product page.', fields: [URL_F('https://shop.com/products/…')], submit: 'Extract', run: post('/v1/scrape/product') },
  { g: 'Scrape', id: 'extract', name: 'CSS selectors', desc: 'One per line as name: selector. Add @attr to read an attribute, for example link: a.buy@href', fields: [URL_F(), { k: 'sel', label: 'Selectors', type: 'textarea', ph: 'title: h1\nprice: .price\nimage: img.main@src' }], submit: 'Extract',
    run: post('/v1/scrape/extract', v => ({ url: v.url, selectors: Object.fromEntries(v.sel.split('\n').map(l => l.split(/:(.*)/s).slice(0, 2).map(x => x.trim())).filter(p => p[0] && p[1])) })) },
  { g: 'Scrape', id: 'aiex', name: 'AI extract', desc: 'Name the fields you want. The AI reads the page and returns them as JSON.', fields: [URL_F(), T('fields', 'Fields (comma separated)', { ph: 'name, price, sku, brand' })], submit: 'Extract',
    run: post('/v1/scrape/ai-extract', v => ({ url: v.url, fields: v.fields.split(',').map(x => x.trim()).filter(Boolean) })) },
  { g: 'Scrape', id: 'sitemap', name: 'Sitemap URLs', desc: 'List every URL in a site’s sitemap.', fields: [T('url', 'Site or sitemap URL', { ph: 'https://shop.com' }), { k: 'limit', label: 'Max URLs', type: 'number', def: 200 }], submit: 'List URLs', run: get('/v1/scrape/sitemap') },

  { g: 'Images', id: 'img', name: 'Edit an image', desc: 'Resize, convert, compress, grayscale, blur or crop to a circle.', submit: 'Process',
    fields: [T('url', 'Image URL', { ph: 'https://…/photo.jpg' }), S('op', 'Action', [['resize', 'Resize'], ['convert', 'Convert / compress'], ['grayscale', 'Grayscale'], ['blur', 'Blur'], ['circle', 'Circle crop'], ['pixelate', 'Pixelate'], ['upscale', 'Upscale'], ['meme', 'Meme text'], ['ascii', 'ASCII art']]),
      { k: 'width', label: 'Width (px)', type: 'number', show: v => v.op === 'resize' }, { k: 'height', label: 'Height (px)', type: 'number', show: v => v.op === 'resize' },
      S('fit', 'Fit', [['contain', 'Keep whole image'], ['cover', 'Fill and crop'], ['stretch', 'Stretch']], { show: v => v.op === 'resize' }),
      { k: 'level', label: 'Blur level (1-100)', type: 'number', def: 20, show: v => v.op === 'blur' }, { k: 'size', label: 'Size (px)', type: 'number', def: 512, show: v => v.op === 'circle' },
      { k: 'pix', label: 'Pixel size', type: 'number', def: 16, show: v => v.op === 'pixelate' }, { k: 'scale', label: 'Scale (2-4x)', type: 'number', def: 2, show: v => v.op === 'upscale' },
      T('top', 'Top text', { show: v => v.op === 'meme' }), T('bottom', 'Bottom text', { show: v => v.op === 'meme' }), { k: 'awidth', label: 'Characters wide', type: 'number', def: 80, show: v => v.op === 'ascii' },
      S('format', 'Output', [['png', 'PNG'], ['jpeg', 'JPEG'], ['webp', 'WebP']]), { k: 'quality', label: 'Quality', type: 'number', def: 85, show: v => v.format !== 'png' }],
    run: v => IMG(x => '/v1/image/' + x.op)(v) },
  { g: 'Images', id: 'colors', name: 'Dominant colors', desc: 'Pull the main colors from an image.', fields: [T('url', 'Image URL'), { k: 'count', label: 'Colors', type: 'number', def: 5 }], submit: 'Find colors', run: post('/v1/image/colors', v => ({ url: v.url, count: +v.count }), 'colors') },
  { g: 'Images', id: 'qr', name: 'QR code', desc: 'Turn a link or text into a QR code.', fields: [T('data', 'Link or text', { ph: 'https://yourshop.com' }), { k: 'size', label: 'Size (px)', type: 'number', def: 512 }, T('fg', 'Code color', { def: 'black' }), T('bg', 'Background', { def: 'white' })], submit: 'Make QR',
    run: async v => { const r = await api('/v1/qr?' + qs(v), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'qr.png' } }; } },

  { g: 'SEO', id: 'audit', name: 'Page audit', desc: 'Checks title, description, headings, canonical, alt text, social tags and structured data. Gives a score and a fix list.', fields: [URL_F()], submit: 'Run audit', run: post('/v1/seo/audit', v => v, 'audit') },
  { g: 'SEO', id: 'links', name: 'Broken links', desc: 'Checks the links on a page and lists the ones that fail.', fields: [URL_F(), { k: 'max_links', label: 'Links to check', type: 'number', def: 30 }], submit: 'Check links', run: post('/v1/seo/links-check', v => ({ url: v.url, max_links: +v.max_links }), 'links') },

  { g: 'AI', id: 'ladybug', name: 'Ladybug (our model)', desc: 'Ladybug 1, our own assistant. Same persona everywhere, backed by OpenRouter.', fields: [{ k: 'message', label: 'Message', type: 'textarea', ph: 'Explain what this API does in two lines' }, T('system', 'Instructions (optional)')], submit: 'Ask Ladybug', run: post('/v1/ai/ladybug', v => ({ message: v.message, system: v.system || '' }), 'text') },
  { g: 'AI', id: 'ladybug-info', name: 'Ladybug model info', desc: 'Which brain backs ladybug-1 right now, and whether a key is configured.', fields: [], submit: 'Show', run: get('/v1/ai/ladybug/info') },
  { g: 'RoboMatic', id: 'robomatic', name: 'RoboMatic chatbot', desc: 'Chat with a RoboMatic.AI bot. Keep the same session id to continue a conversation.',
    fields: [{ k: 'message', label: 'Message', type: 'textarea', ph: "What's 2 plus 5?" }, T('session_id', 'Session id (optional)', { ph: 'leave empty to start a new chat' }), T('timezone', 'Timezone (optional)', { ph: 'Africa/Harare' })],
    submit: 'Send', run: async v => { const d = await api('/v1/robomatic/chat', { method: 'POST', json: { message: v.message, session_id: v.session_id || null, timezone: v.timezone || null } }); return { kind: 'text', data: { text: d.text + `\n\n(session: ${d.session_id})`, provider: 'RoboMatic', model: d.who || '' } }; } },
  { g: 'RoboMatic', id: 'robomatic-status', name: 'RoboMatic status', desc: 'Is the chatbot connected, which bot id is used. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/robomatic/status') },
  { g: 'SoundCloud', id: 'sc-search', name: 'Search SoundCloud', desc: 'Find tracks, playlists, albums or users.',
    fields: [S('tool', 'Search for', [['search_tracks', 'Tracks'], ['search_playlists', 'Playlists'], ['search_albums', 'Albums'], ['search_users', 'Users']]), T('term', 'Search term', { ph: 'lofi beats' }), { k: 'limit', label: 'Results', type: 'number', def: 10 }],
    submit: 'Search', run: async v => ({ kind: 'sc', data: await api('/v1/soundcloud/' + v.tool + '?' + qs({ term: v.term, limit: v.limit })) }) },
  { g: 'SoundCloud', id: 'sc-suggest', name: 'Search suggestions', desc: 'Autocomplete ideas for a search term.', fields: [T('term', 'Start typing', { ph: 'lo' })], submit: 'Suggest', run: get('/v1/soundcloud/autocomplete') },
  { g: 'SoundCloud', id: 'sc-home', name: 'SoundCloud trending', desc: 'What visitors see on the SoundCloud home page right now.', fields: [], submit: 'Show', run: async () => ({ kind: 'sc', data: await api('/v1/soundcloud/home') }) },
  { g: 'SoundCloud', id: 'sc-user', name: 'Artist profile', desc: 'Profile of a SoundCloud user. Paste the profile link or the username.', fields: [T('user', 'User link or name', { ph: 'https://soundcloud.com/lofi_chill' })], submit: 'Look up', run: async v => ({ kind: 'sc', data: await api('/v1/soundcloud/user_profile?' + qs({ user: v.user })) }) },
  { g: 'SoundCloud', id: 'sc-user-tracks', name: 'Artist tracks', desc: 'Tracks uploaded by a user, or their most popular ones.',
    fields: [T('user', 'User link or name', { ph: 'https://soundcloud.com/lofi_chill' }), S('tool', 'Show', [['user_tracks', 'Latest tracks'], ['user_popular_tracks', 'Most popular'], ['user_albums', 'Albums'], ['user_playlists', 'Playlists']]), { k: 'limit', label: 'Results', type: 'number', def: 10 }],
    submit: 'Show', run: async v => ({ kind: 'sc', data: await api('/v1/soundcloud/' + v.tool + '?' + qs({ user: v.user, limit: v.limit })) }) },
  { g: 'SoundCloud', id: 'sc-playlist', name: 'Playlist or album tracks', desc: 'All tracks in a playlist or album.', fields: [T('playlist', 'Playlist link', { ph: 'https://soundcloud.com/user/sets/name' }), { k: 'limit', label: 'Results', type: 'number', def: 20 }], submit: 'Show tracks', run: async v => ({ kind: 'sc', data: await api('/v1/soundcloud/playlist_tracks?' + qs({ playlist: v.playlist, limit: v.limit })) }) },
  { g: 'SoundCloud', id: 'sc-track', name: 'Track details', desc: 'Full details of one track, plus its comments.', fields: [T('track', 'Track link', { ph: 'https://soundcloud.com/artist/track' }), S('tool', 'Show', [['track_metadata', 'Details'], ['track_comments', 'Comments']])], submit: 'Show', run: async v => ({ kind: v.tool === 'track_metadata' ? 'sc' : 'json', data: await api('/v1/soundcloud/' + v.tool + '?' + qs({ track: v.track })) }) },
  { g: 'SoundCloud', id: 'sc-status', name: 'SoundCloud status', desc: 'Key pool and the list of tools. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/soundcloud/status') },
  { g: 'Stem splitter', id: 'sb-split', name: 'Vocal remover and stem splitter', desc: 'Upload a song and get vocals, drums, bass and the rest as separate tracks. It can take a minute or two.',
    fields: [{ k: 'file', label: 'Song (mp3, wav...)', type: 'file' }],
    submit: 'Split song', run: async v => { if (!v.file) throw new Error('Choose an audio file first.'); const f = new FormData(); f.append('file', v.file); return { kind: 'stems', data: await api('/v1/splitbeat/split', { method: 'POST', form: f }) }; } },
  { g: 'Stem splitter', id: 'sb-status', name: 'Stem splitter status', desc: 'Key pool and upload limit. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/splitbeat/status') },
  { g: 'Apple Music', id: 'am-download', name: 'Apple Music track (owner only)', desc: 'Get download details for one Apple Music track link.', fields: [T('url', 'Track link', { ph: 'https://music.apple.com/us/song/...' })], submit: 'Get track', run: get('/v1/applemusic/download') },
  { g: 'Apple Music', id: 'am-batch', name: 'Apple Music batch (owner only)', desc: 'Up to 10 track links, one per line.', fields: [{ k: 'urls', label: 'Track links (one per line)', type: 'textarea', ph: 'https://music.apple.com/us/song/...' }], submit: 'Get tracks', run: post('/v1/applemusic/batch', v => ({ urls: String(v.urls || '').split(/\s+/).filter(Boolean).slice(0, 10) })) },
  { g: 'Apple Music', id: 'am-status', name: 'Apple Music status', desc: 'Key pool state. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/applemusic/status') },
  { g: 'Text to anything', id: 'tta-qr', name: 'QR code', desc: 'Make a QR code image for any link or text.', fields: [T('content', 'Link or text', { ph: 'https://ladybug-api-7knw.onrender.com' }), { k: 'width', label: 'Size (px)', type: 'number', def: 300 }, T('darkColor', 'Dark colour (optional)', { ph: '#000000' }), T('lightColor', 'Light colour (optional)', { ph: '#ffffff' })],
    submit: 'Create QR', run: async v => { const { blob } = await api('/v1/tta/qr?' + qs({ content: v.content, width: v.width, darkColor: v.darkColor, lightColor: v.lightColor }), { blob: true }); return { kind: 'ttaimg', data: { blob, name: 'qr.png' } }; } },
  { g: 'Text to anything', id: 'tta-barcode', name: 'Barcode', desc: 'Make a barcode image (Code 128, EAN-13, UPC-A and more).', fields: [T('content', 'Number or text', { def: '123456789012' }), S('type', 'Type', ['code128', 'ean13', 'ean8', 'upca', 'code39', 'itf14', 'datamatrix', 'pdf417'].map(x => [x, x])), S('includeText', 'Print the number under it', [['true', 'Yes'], ['false', 'No']])],
    submit: 'Create barcode', run: async v => { const { blob } = await api('/v1/tta/barcode?' + qs({ content: v.content, type: v.type, includeText: v.includeText }), { blob: true }); return { kind: 'ttaimg', data: { blob, name: 'barcode.png' } }; } },
  { g: 'Text to anything', id: 'tta-pdf', name: 'HTML to PDF', desc: 'Turn HTML into a PDF (invoice, label, certificate). The free plan adds a small "preview" stamp.', fields: [{ k: 'html', label: 'HTML', type: 'textarea', def: '<h1>Invoice #1001</h1><p>Thank you for your order.</p>' }, S('format', 'Paper', ['A4', 'A5', 'A3', 'Letter', 'Legal'].map(x => [x, x])), S('landscape', 'Orientation', [['false', 'Portrait'], ['true', 'Landscape']])],
    submit: 'Make PDF', run: async v => { const { blob } = await api('/v1/tta/pdf', { method: 'POST', json: { html: v.html, format: v.format, landscape: v.landscape === 'true', margin: 24 }, blob: true }); return { kind: 'ttapdf', data: { blob, name: 'document.pdf' } }; } },
  { g: 'Text to anything', id: 'tta-ocr', name: 'Read text from an image (OCR)', desc: 'Upload a photo or scan and get the text in it.', fields: [{ k: 'file', label: 'Image or PDF', type: 'file' }, T('language', 'Language code', { def: 'eng', ph: 'eng, deu, hun, fra, spa' })],
    submit: 'Read text', run: async v => { if (!v.file) throw new Error('Choose an image first.'); const f = new FormData(); f.append('image', v.file); f.append('language', v.language || 'eng'); f.append('mode', 'text'); const d = await api('/v1/tta/ocr', { method: 'POST', form: f }); return { kind: 'text', data: { text: d.text || d.result || JSON.stringify(d, null, 2), provider: 'OCR', model: v.language || 'eng' } }; } },
  { g: 'Text to anything', id: 'tta-status', name: 'Text to anything status', desc: 'Key pool and PDF mode. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/tta/status') },
  { g: 'More', id: 'x-shot-pro', name: 'Website screenshot (full page / mobile)', desc: 'Hosted capture with full-page, phone and retina options. Our own screenshot above is the default.', fields: [T('url', 'Page URL', { ph: 'https://yourshop.com' }), S('full_page', 'Capture', [['false', 'Top of the page'], ['true', 'Whole page']]), S('mobile', 'Device', [['false', 'Desktop'], ['true', 'Phone']]), S('format', 'Format', [['jpeg', 'JPEG'], ['png', 'PNG'], ['webp', 'WebP']])],
    submit: 'Capture', run: async v => { const { blob } = await api('/v1/screenshot/pro?' + qs({ url: v.url, full_page: v.full_page, mobile: v.mobile, format: v.format, width: v.mobile === 'true' ? 390 : 1280, height: v.mobile === 'true' ? 844 : 800 }), { blob: true }); return { kind: 'ttaimg', data: { blob, name: 'screenshot.' + (v.format === 'jpeg' ? 'jpg' : v.format) } }; } },
  { g: 'AI', id: 'chat', name: 'Ask AI', desc: 'Send any prompt.', fields: [{ k: 'prompt', label: 'Prompt', type: 'textarea' }, T('system', 'Instructions (optional)', { ph: 'You are a helpful shop assistant' })], submit: 'Ask', run: post('/v1/ai/chat', v => v, 'text') },
  { g: 'AI', id: 'ask', name: 'Quick question', desc: 'Short one-shot question (800 characters max). Handy for bots.', fields: [T('q', 'Question'), T('system', 'Instructions (optional)')], submit: 'Ask', run: get('/v1/ai/ask', 'text') },
  { g: 'AI', id: 'aiimg', name: 'AI image', desc: 'Generate an image from a description.', fields: [{ k: 'prompt', label: 'Describe the image', type: 'textarea', ph: 'A ceramic mug on a sunlit wooden table, product photo' }, S('size', 'Shape', [['1024x1024', 'Square'], ['1536x1024', 'Landscape'], ['1024x1536', 'Portrait']])], submit: 'Generate',
    run: async v => { const r = await api('/v1/ai/image', { method: 'POST', json: { prompt: v.prompt, size: v.size }, blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'ai-image.png' } }; } },
  { g: 'AI', id: 'tts', name: 'Text to speech', desc: 'Turn text into an MP3 voice-over.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, S('voice', 'Voice', ['alloy', 'ash', 'coral', 'echo', 'fable', 'nova', 'onyx', 'sage', 'shimmer', 'hu-HU-NoemiNeural', 'hu-HU-TamasNeural', 'es-ES-ElviraNeural', 'fr-FR-DeniseNeural', 'de-DE-KatjaNeural', 'ja-JP-NanamiNeural', 'pt-BR-FranciscaNeural'].map(x => [x, x]))], submit: 'Speak',
    run: async v => { const r = await api('/v1/ai/tts', { method: 'POST', json: { text: v.text, voice: v.voice }, blob: true }); return { kind: 'audio', data: { blob: r.blob, name: 'speech.mp3' } }; } },
  { g: 'AI', id: 'mod', name: 'Safety check', desc: 'Flags unsafe or adult text and images. Use it on customer uploads.', fields: [{ k: 'text', label: 'Text (optional)', type: 'textarea' }, T('image_url', 'Image URL (optional)')], submit: 'Check', run: post('/v1/ai/moderate', v => ({ text: v.text || null, image_url: v.image_url || null })) },
  { g: 'AI', id: 'desc', name: 'Product description', desc: 'Write a description for a product.', fields: [T('product_name', 'Product'), { k: 'details', label: 'Details', type: 'textarea', ph: 'Material, size, who it is for…' }, T('tone', 'Tone', { def: 'friendly and persuasive' }), T('language', 'Language', { def: 'English' }), S('length', 'Length', [['short', 'Short'], ['medium', 'Medium'], ['long', 'Long']], { def: 'medium' })], submit: 'Write', run: post('/v1/ai/product-description', v => v, 'text') },
  { g: 'AI', id: 'seo', name: 'SEO title and description', desc: 'Meta title, meta description and keywords from page content.', fields: [{ k: 'content', label: 'Page or product text', type: 'textarea' }, T('language', 'Language', { def: 'English' })], submit: 'Generate', run: post('/v1/ai/seo-meta', v => v, 'text') },
  { g: 'AI', id: 'reply', name: 'Customer reply', desc: 'Draft an answer to a customer. Nothing is sent.', fields: [{ k: 'message', label: 'Customer message', type: 'textarea' }, { k: 'context', label: 'Facts to use', type: 'textarea', ph: 'Order status, return policy…' }, T('tone', 'Tone', { def: 'warm and professional' })], submit: 'Draft reply', run: post('/v1/ai/customer-reply', v => v, 'text') },
  { g: 'AI', id: 'trans', name: 'Translate', desc: 'Translate text into any language.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, T('target_language', 'Translate to', { ph: 'Hungarian' })], submit: 'Translate', run: post('/v1/ai/translate', v => v, 'text') },
  { g: 'AI', id: 'sum', name: 'Summarize', desc: 'Shorten long text.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }], submit: 'Summarize', run: post('/v1/ai/summarize', v => v, 'text') },
  { g: 'AI', id: 'rewrite', name: 'Rewrite', desc: 'Rewrite text with your instruction.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, T('instruction', 'Instruction', { def: 'Make it shorter and more persuasive' })], submit: 'Rewrite', run: post('/v1/ai/rewrite', v => v, 'text') },
  { g: 'AI', id: 'class', name: 'Classify', desc: 'Sort text into one of your labels.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, T('labels', 'Labels (comma separated)', { ph: 'complaint, question, praise' })], submit: 'Classify', run: post('/v1/ai/classify', v => ({ text: v.text, labels: v.labels.split(',').map(x => x.trim()).filter(Boolean) })) },

  { g: 'Anime', id: 'a-search', name: 'Search anime or manga', desc: 'Find any title with score, episodes, studio, genres and trailer.', fields: [T('q', 'Title', { ph: 'Steins;Gate' }), S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']]), { k: 'limit', label: 'Results', type: 'number', def: 5 }], submit: 'Search', run: get('/v1/anime/search', 'anime') },
  { g: 'Anime', id: 'a-info', name: 'Anime details', desc: 'Full details of the best match for a name.', fields: [T('q', 'Title', { ph: 'Cowboy Bebop' }), S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']])], submit: 'Get details', run: get('/v1/anime/info', 'anime') },
  { g: 'Anime', id: 'a-top', name: 'Top charts', desc: 'Best rated, most popular or trending right now.', fields: [S('by', 'Chart', [['score', 'Top rated'], ['popularity', 'Most popular'], ['trending', 'Trending now']]), S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']]), T('genre', 'Genre (optional)', { ph: 'Action' }), { k: 'limit', label: 'Results', type: 'number', def: 10 }], submit: 'Show chart', run: get('/v1/anime/top', 'anime') },
  { g: 'Anime', id: 'a-random', name: 'Random anime', desc: 'Can’t decide what to watch? Get a random popular title.', fields: [S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']]), T('genre', 'Genre (optional)', { ph: 'Romance' })], submit: 'Surprise me', run: get('/v1/anime/random', 'anime') },
  { g: 'Anime', id: 'a-season', name: 'Seasonal anime', desc: 'What is airing this season, or any past one.', fields: [{ k: 'year', label: 'Year (blank = now)', type: 'number' }, S('season', 'Season', [['', 'Current'], ['WINTER', 'Winter'], ['SPRING', 'Spring'], ['SUMMER', 'Summer'], ['FALL', 'Fall']]), { k: 'limit', label: 'Results', type: 'number', def: 12 }], submit: 'Show season', run: get('/v1/anime/season', 'anime') },
  { g: 'Anime', id: 'a-airing', name: 'Airing schedule', desc: 'Episodes releasing in the next days, soonest first.', fields: [{ k: 'days', label: 'Next days', type: 'number', def: 3 }, { k: 'limit', label: 'Results', type: 'number', def: 20 }], submit: 'Show schedule', run: get('/v1/anime/airing', 'airing') },
  { g: 'Anime', id: 'a-char', name: 'Character lookup', desc: 'Profile, image and the shows a character appears in.', fields: [T('q', 'Character', { ph: 'Lelouch' })], submit: 'Look up', run: get('/v1/anime/character', 'character') },
  { g: 'Anime', id: 'a-quote', name: 'Random quote', desc: 'An anime quote, optionally from one show or character. The source allows about 5 per hour.', fields: [T('anime', 'Anime (optional)'), T('character', 'Character (optional)')], submit: 'Get quote', run: get('/v1/anime/quote', 'quote') },
  { g: 'Anime', id: 'a-image', name: 'Anime image', desc: 'A random safe-for-work anime picture.', fields: [S('category', 'Style', [['waifu', 'Waifu'], ['neko', 'Neko'], ['husbando', 'Husbando'], ['kitsune', 'Kitsune']])], submit: 'Get image', run: get('/v1/anime/image', 'pic') },
  { g: 'Anime', id: 'a-react', name: 'Reaction GIF', desc: 'Hug, pat, kiss, slap, dance and 35 more animated reactions.', fields: [S('action', 'Reaction', ['hug', 'pat', 'kiss', 'slap', 'cry', 'dance', 'laugh', 'happy', 'blush', 'wave', 'wink', 'smile', 'smug', 'poke', 'punch', 'kick', 'bite', 'cuddle', 'highfive', 'handhold', 'facepalm', 'shrug', 'nod', 'nope', 'pout', 'stare', 'sleep', 'yawn', 'bored', 'baka', 'think', 'thumbsup', 'tickle', 'feed', 'nom', 'peck', 'lurk', 'shoot', 'yeet', 'handshake'].map(x => [x, x]))], submit: 'Get GIF', run: get('/v1/anime/react', 'pic') },
  { g: 'Anime', id: 'a-trace', name: 'Find anime from a screenshot', desc: 'Paste a screenshot link. Returns the show, episode and timestamp.', fields: [T('url', 'Screenshot URL', { ph: 'https://…/screenshot.jpg' })], submit: 'Find it', run: get('/v1/anime/trace', 'trace') },
  { g: 'Anime', id: 'a-actions', name: 'Reaction list', desc: 'All reaction actions you can use with Reaction GIF.', fields: [], submit: 'Show actions', run: get('/v1/anime/actions') },

  { g: 'Anime', id: 'a-rec', name: 'Recommendations', desc: 'If you liked this, watch these. Best rated by AniList users first.', fields: [T('q', 'Title', { def: 'Death Note' }), S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']]), { k: 'limit', label: 'Results', type: 'number', def: 10 }], submit: 'Recommend', run: get('/v1/anime/recommend', 'anime') },
  { g: 'Anime', id: 'a-disc', name: 'Discover (filters)', desc: 'Filter by genre, tag, year, format, status and minimum score.', fields: [T('genre', 'Genres (comma separated)', { ph: 'Romance,Comedy' }), T('tag', 'Tags (comma separated)', { ph: 'Isekai' }), { k: 'year', label: 'Year', type: 'number' }, S('format', 'Format', [['', 'Any'], ['TV', 'TV'], ['MOVIE', 'Movie'], ['OVA', 'OVA'], ['ONA', 'ONA'], ['MANGA', 'Manga'], ['NOVEL', 'Light novel']]), S('status', 'Status', [['', 'Any'], ['RELEASING', 'Airing'], ['FINISHED', 'Finished'], ['NOT_YET_RELEASED', 'Upcoming']]), { k: 'min_score', label: 'Min score (0-100)', type: 'number' }, S('sort', 'Sort by', [['POPULARITY_DESC', 'Popularity'], ['SCORE_DESC', 'Score'], ['TRENDING_DESC', 'Trending'], ['START_DATE_DESC', 'Newest'], ['FAVOURITES_DESC', 'Favourites']]), S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']])], submit: 'Discover', run: get('/v1/anime/discover', 'anime') },
  { g: 'Anime', id: 'a-cast', name: 'Cast & voice actors', desc: 'Main and supporting characters with their voice actors.', fields: [T('q', 'Anime', { def: 'Frieren' }), { k: 'limit', label: 'Characters', type: 'number', def: 15 }], submit: 'Show cast', run: get('/v1/anime/characters') },
  { g: 'Anime', id: 'a-rel', name: 'Franchise map', desc: 'Sequels, prequels, source manga, side stories and spin-offs.', fields: [T('q', 'Title', { def: 'Attack on Titan' }), S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']])], submit: 'Map it', run: get('/v1/anime/relations') },
  { g: 'Anime', id: 'a-sched', name: 'Episode schedule', desc: 'Upcoming air dates for one anime (times are unix seconds, UTC).', fields: [T('q', 'Anime', { def: 'One Piece' }), { k: 'limit', label: 'Episodes', type: 'number', def: 12 }], submit: 'Show schedule', run: get('/v1/anime/schedule') },
  { g: 'Anime', id: 'a-studio', name: 'Studio', desc: 'An animation studio and its most popular productions.', fields: [T('q', 'Studio', { def: 'MAPPA' }), { k: 'limit', label: 'Works', type: 'number', def: 10 }], submit: 'Look up', run: get('/v1/anime/studio') },
  { g: 'Anime', id: 'a-staff', name: 'Creator / voice actor', desc: 'Directors, mangaka and voice actors with bio and best known works.', fields: [T('q', 'Name', { def: 'Hayao Miyazaki' }), { k: 'limit', label: 'Works', type: 'number', def: 10 }], submit: 'Look up', run: get('/v1/anime/staff') },
  { g: 'Anime', id: 'a-bday', name: 'Birthdays today', desc: 'Characters whose birthday is today, most loved first.', fields: [{ k: 'limit', label: 'Results', type: 'number', def: 15 }], submit: 'Show birthdays', run: get('/v1/anime/birthdays') },
  { g: 'Anime', id: 'a-cmp', name: 'Compare two titles', desc: 'Side by side, with a verdict on score and popularity.', fields: [T('a', 'First', { def: 'Naruto' }), T('b', 'Second', { def: 'Bleach' }), S('type', 'Type', [['ANIME', 'Anime'], ['MANGA', 'Manga']])], submit: 'Compare', run: get('/v1/anime/compare') },
  { g: 'Anime', id: 'a-genres', name: 'Genres & tags', desc: 'Every genre, or the tags in one category, to use with Discover.', fields: [T('category', 'Tag category (blank = list genres)', { ph: 'Theme-Fantasy' })], submit: 'List', run: v => get(v.category ? '/v1/anime/tags' : '/v1/anime/genres')(v) },
  { g: 'Business', id: 'b-vat', name: 'VAT calculator', desc: 'Add VAT to a net price or split it out of a gross price. Standard rate by country, or type your own.', fields: [{ k: 'amount', label: 'Amount', type: 'number', def: 100 }, T('country', 'Country code', { def: 'HU' }), { k: 'rate', label: 'Rate % (overrides country)', type: 'number' }, S('mode', 'Mode', [['add', 'Add VAT to net'], ['remove', 'Remove VAT from gross']])], submit: 'Calculate', run: get('/v1/business/vat') },
  { g: 'Business', id: 'b-price', name: 'Price, margin & markup', desc: 'Give cost plus margin or markup to get a price, or cost plus price to see what you make.', fields: [{ k: 'cost', label: 'Cost', type: 'number', def: 60 }, { k: 'margin', label: 'Margin %', type: 'number', def: 40 }, { k: 'markup', label: 'Markup %', type: 'number' }, { k: 'price', label: 'Price', type: 'number' }], submit: 'Calculate', run: get('/v1/business/pricing') },
  { g: 'Business', id: 'b-disc', name: 'Discount calculator', desc: 'Stacked discounts are applied in order: 20,10 is 28% off, not 30%.', fields: [{ k: 'price', label: 'Price', type: 'number', def: 100 }, T('percent', 'Percent off (comma separated)', { def: '20,10' }), { k: 'quantity', label: 'Quantity', type: 'number', def: 1 }], submit: 'Calculate', run: get('/v1/business/discount') },
  { g: 'Business', id: 'b-be', name: 'Break-even', desc: 'Units and revenue needed to cover fixed costs and a profit target.', fields: [{ k: 'fixed_costs', label: 'Fixed costs', type: 'number', def: 1000 }, { k: 'price', label: 'Price per unit', type: 'number', def: 30 }, { k: 'variable_cost', label: 'Variable cost per unit', type: 'number', def: 10 }, { k: 'target_profit', label: 'Profit target', type: 'number', def: 0 }], submit: 'Calculate', run: get('/v1/business/break-even') },
  { g: 'Business', id: 'b-roi', name: 'ROI', desc: 'Return on investment, and the annualised rate if you give years.', fields: [{ k: 'invested', label: 'Invested', type: 'number', def: 1000 }, { k: 'returned', label: 'Returned', type: 'number', def: 1500 }, { k: 'years', label: 'Years (optional)', type: 'number' }], submit: 'Calculate', run: get('/v1/business/roi') },
  { g: 'Business', id: 'b-loan', name: 'Loan calculator', desc: 'Monthly payment, total interest and an optional amortisation table.', fields: [{ k: 'principal', label: 'Amount', type: 'number', def: 100000 }, { k: 'annual_rate', label: 'Yearly rate %', type: 'number', def: 6 }, { k: 'months', label: 'Months', type: 'number', def: 360 }, S('schedule', 'Full schedule', [['false', 'No'], ['true', 'Yes']])], submit: 'Calculate', run: get('/v1/business/loan') },
  { g: 'Business', id: 'b-comp', name: 'Compound growth', desc: 'Future value with optional monthly deposits.', fields: [{ k: 'principal', label: 'Start amount', type: 'number', def: 1000 }, { k: 'annual_rate', label: 'Yearly rate %', type: 'number', def: 7 }, { k: 'years', label: 'Years', type: 'number', def: 10 }, { k: 'monthly_contribution', label: 'Monthly deposit', type: 'number', def: 100 }], submit: 'Calculate', run: get('/v1/business/compound') },
  { g: 'Business', id: 'b-saas', name: 'SaaS metrics', desc: 'MRR, ARR, churn, LTV, CAC, LTV:CAC and payback for one month.', fields: [{ k: 'customers', label: 'Customers', type: 'number', def: 100 }, { k: 'mrr', label: 'MRR', type: 'number', def: 5000 }, { k: 'churned', label: 'Churned this month', type: 'number', def: 5 }, { k: 'new_customers', label: 'New customers', type: 'number', def: 10 }, { k: 'marketing_spend', label: 'Marketing spend', type: 'number', def: 2000 }, { k: 'gross_margin_pct', label: 'Gross margin %', type: 'number', def: 80 }], submit: 'Calculate', run: get('/v1/business/saas-metrics') },
  { g: 'Business', id: 'b-reorder', name: 'Stock reorder point', desc: 'When to reorder, plus economic order quantity if you add order and holding costs.', fields: [{ k: 'daily_demand', label: 'Units sold per day', type: 'number', def: 10 }, { k: 'lead_time_days', label: 'Supplier lead time (days)', type: 'number', def: 7 }, { k: 'safety_days', label: 'Safety days', type: 'number', def: 3 }, { k: 'order_cost', label: 'Cost per order', type: 'number' }, { k: 'holding_cost_per_unit_year', label: 'Holding cost per unit per year', type: 'number' }], submit: 'Calculate', run: get('/v1/business/reorder') },
  { g: 'Business', id: 'b-vol', name: 'Shipping weight', desc: 'Volumetric vs actual weight. Couriers bill the larger one.', fields: [{ k: 'length_cm', label: 'Length cm', type: 'number', def: 50 }, { k: 'width_cm', label: 'Width cm', type: 'number', def: 40 }, { k: 'height_cm', label: 'Height cm', type: 'number', def: 30 }, { k: 'weight_kg', label: 'Actual weight kg', type: 'number', def: 5 }, { k: 'divisor', label: 'Divisor', type: 'number', def: 5000 }], submit: 'Calculate', run: get('/v1/business/volumetric') },
  { g: 'Business', id: 'b-gtin', name: 'Barcode check (EAN/UPC)', desc: 'Validate a barcode by its check digit, or compute the missing last digit.', fields: [T('code', 'Barcode', { def: '4006381333931' }), S('generate', 'Mode', [['false', 'Validate full code'], ['true', 'Compute check digit']])], submit: 'Check', run: get('/v1/business/gtin') },
  { g: 'Business', id: 'b-iban', name: 'IBAN check', desc: 'Structure and checksum. Does not confirm the account exists.', fields: [T('iban', 'IBAN', { def: 'GB82 WEST 1234 5698 7654 32' })], submit: 'Check', run: get('/v1/business/iban') },
  { g: 'Business', id: 'b-vatid', name: 'VAT number format', desc: 'Checks the shape of an EU/UK VAT number. Use VIES to confirm it is registered.', fields: [T('number', 'VAT number', { def: 'HU12345678' })], submit: 'Check', run: get('/v1/business/vat-id') },
  { g: 'Business', id: 'b-utm', name: 'UTM link builder', desc: 'Tidy tracking parameters added to any link.', fields: [T('url', 'Link', { def: 'https://example.com/shop' }), T('source', 'Source', { def: 'newsletter' }), T('medium', 'Medium', { def: 'email' }), T('campaign', 'Campaign', { def: 'summer sale' }), T('term', 'Term (optional)'), T('content', 'Content (optional)')], submit: 'Build link', run: get('/v1/business/utm') },
  { g: 'Business', id: 'b-days', name: 'Business days', desc: 'Add working days to a date, or count them between two dates. Skips weekends and holidays you list.', fields: [T('start', 'Start (YYYY-MM-DD)', { def: new Date().toISOString().slice(0, 10) }), { k: 'days', label: 'Days to add', type: 'number', def: 5 }, T('end', 'End date (to count instead)'), T('holidays', 'Holidays (comma separated dates)')], submit: 'Calculate', run: get('/v1/business/business-days') },
  { g: 'Business', id: 'b-inv', name: 'Invoice builder', desc: 'Totals, tax breakdown, discount and due date. Download the page, open it and Save as PDF.', fields: [T('number', 'Invoice number', { def: 'INV-001' }), T('seller', 'Your business name', { def: 'My Shop' }), T('buyer', 'Customer name', { def: 'Customer' }), T('currency', 'Currency', { def: 'USD' }), { k: 'tax_rate', label: 'Tax rate %', type: 'number', def: 0 }, { k: 'discount_pct', label: 'Discount %', type: 'number', def: 0 }, { k: 'items', label: 'Items (JSON)', type: 'textarea', def: '[{"description":"Widget","quantity":2,"unit_price":50}]' }], submit: 'Build invoice', run: async v => { let items; try { items = JSON.parse(v.items); } catch { throw new Error('Items must be valid JSON, like [{"description":"Widget","quantity":2,"unit_price":50}]'); } const d = await api('/v1/business/invoice', { method: 'POST', json: { number: v.number, seller: { name: v.seller }, buyer: { name: v.buyer }, currency: v.currency || 'USD', tax_rate: +v.tax_rate || 0, discount_pct: +v.discount_pct || 0, items } }); const html = d.html; delete d.html; return { kind: 'invoice', data: { invoice: d, html } }; } },

  CARD('welcome'), CARD('goodbye'),

  { g: 'More', id: 'x-lyrics', name: 'Lyrics', desc: 'Find song lyrics by title and artist.', fields: [T('query', 'Song', { ph: 'Blinding Lights The Weeknd' })], submit: 'Find lyrics', run: get('/v1/lyrics', 'lyrics') },
  { g: 'More', id: 'x-shot', name: 'Website screenshot', desc: 'PNG screenshot of any public page.', fields: [T('url', 'Page URL', { ph: 'https://yourshop.com' })], submit: 'Capture', run: async v => { const r = await api('/v1/screenshot?' + qs({ url: v.url }), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'screenshot.png' } }; } },
  { g: 'Ntandomods Quotes', id: 'nq-random', name: 'Random quote', desc: 'A random quote from the 1,000 in the Ntandomods collection. Optionally filter by author or word.', fields: [T('author', 'Author (optional)', { ph: 'Rumi' }), T('q', 'Word or phrase (optional)', { ph: 'love' }), { k: 'count', label: 'How many', type: 'number', def: 1 }], submit: 'Get quote', run: get('/v1/ntandomods/quotes/random') },
  { g: 'Ntandomods Quotes', id: 'nq-daily', name: 'Quote of the day', desc: 'The same quote for everyone all day (resets at midnight UTC).', fields: [], submit: 'Show', run: get('/v1/ntandomods/quotes/daily') },
  { g: 'Ntandomods Quotes', id: 'nq-search', name: 'Search quotes', desc: 'Find quotes by word or author. Browse all 1,000 page by page.', fields: [T('q', 'Word or phrase', { ph: 'courage' }), T('author', 'Author (optional)', { ph: 'Rumi' }), { k: 'limit', label: 'Per page', type: 'number', def: 10 }, { k: 'page', label: 'Page', type: 'number', def: 1 }], submit: 'Search', run: get('/v1/ntandomods/quotes') },
  { g: 'Ntandomods Quotes', id: 'nq-authors', name: 'All authors', desc: 'Every author in the collection and how many quotes they have.', fields: [], submit: 'List authors', run: get('/v1/ntandomods/authors') },
  { g: 'Ntandomods Anime', id: 'na-gif', name: 'Anime GIFs', desc: 'Reaction GIFs: hug, pat, dance, slap and 36 more.', fields: [T('action', 'Action', { def: 'hug' }), { k: 'count', label: 'How many', type: 'number', def: 1 }], submit: 'Get GIFs', run: get('/v1/ntandomods/gifs') },
  { g: 'Ntandomods Anime', id: 'na-pair', name: 'GIF with caption', desc: 'A caption like "Ntando hugs Tendai" plus the GIF.', fields: [T('action', 'Action', { def: 'hug' }), T('from', 'From', { def: 'Ntando' }), T('to', 'To', { def: 'Tendai' })], submit: 'Make it', run: get('/v1/ntandomods/gifs/pair') },
  { g: 'Ntandomods Anime', id: 'na-zim-airing', name: 'Zim Anime: airing (Harare time)', desc: 'Upcoming anime episodes with Harare air times.', fields: [{ k: 'days', label: 'Days ahead', type: 'number', def: 7 }, { k: 'limit', label: 'How many', type: 'number', def: 20 }], submit: 'Show', run: get('/v1/ntandomods/zim/airing') },
  { g: 'Ntandomods Anime', id: 'na-zim-today', name: 'Zim Anime: airing today', desc: 'Episodes airing today in Zimbabwe.', fields: [], submit: 'Show', run: get('/v1/ntandomods/zim/today') },
  { g: 'Ntandomods Anime', id: 'na-zim-daily', name: 'Zim Anime: anime of the day', desc: 'The same anime for everyone all day.', fields: [], submit: 'Show', run: get('/v1/ntandomods/zim/daily') },
  { g: 'Ntandomods Anime', id: 'na-zim-picks', name: 'Zim Anime: picks by mood', desc: 'Hand picked anime for your mood.', fields: [S('mood', 'Mood', [['hype', 'Hype'], ['chill', 'Chill'], ['funny', 'Funny'], ['emotional', 'Emotional'], ['romance', 'Romance'], ['dark', 'Dark'], ['classic', 'Classic'], ['starter', 'Starter'], ['sports', 'Sports']])], submit: 'Pick', run: get('/v1/ntandomods/zim/picks') },
  { g: 'Ntandomods Anime', id: 'na-zim-card', name: 'Zim Anime: mood card', desc: 'Anime + quote + GIF in one.', fields: [S('mood', 'Mood', [['chill', 'Chill'], ['hype', 'Hype'], ['funny', 'Funny'], ['emotional', 'Emotional'], ['romance', 'Romance'], ['dark', 'Dark'], ['classic', 'Classic'], ['starter', 'Starter'], ['sports', 'Sports']])], submit: 'Get card', run: get('/v1/ntandomods/zim/card') },
  { g: 'Ntandomods Watch', id: 'nw-shows', name: 'Search TV shows', desc: 'Find any TV show: rating, network, status, summary.', fields: [T('q', 'Show', { ph: 'Breaking Bad' })], submit: 'Search', run: get('/v1/ntandomods/watch/shows/search') },
  { g: 'Ntandomods Watch', id: 'nw-movies', name: 'Search movies', desc: 'Film summary, poster and link.', fields: [T('q', 'Movie', { ph: 'Black Panther' })], submit: 'Search', run: get('/v1/ntandomods/watch/movies/search') },
  { g: 'Ntandomods Watch', id: 'nw-tv', name: 'On TV today', desc: 'What airs on TV today for a country.', fields: [T('country', 'Country code', { def: 'US' }), T('date', 'Date (YYYY-MM-DD, optional)', { ph: '2026-12-19' })], submit: 'Show', run: get('/v1/ntandomods/watch/live/tv') },
  { g: 'Ntandomods Watch', id: 'nw-now', name: 'On air right now', desc: 'Shows airing at this moment.', fields: [T('country', 'Country code', { def: 'US' })], submit: 'Show', run: get('/v1/ntandomods/watch/live/now') },
  { g: 'Ntandomods Watch', id: 'nw-stream', name: 'Streaming today', desc: 'What drops on streaming and web channels today.', fields: [], submit: 'Show', run: get('/v1/ntandomods/watch/live/streaming') },
  { g: 'DStv', id: 'dstv-channels', name: 'DStv free channels', desc: 'The DStv free-to-air line-up with channel numbers.', fields: [T('q', 'Name (optional)', { ph: 'SABC' }), T('country', 'Country (ZA or ZW, optional)', { ph: 'ZW' })], submit: 'Show', run: get('/v1/dstv/channels') },
  { g: 'DStv', id: 'dstv-zbc', name: 'ZBC (Zimbabwe)', desc: 'ZBC TV and ZBC News with the official player link.', fields: [], submit: 'Show', run: get('/v1/dstv/zbc') },
  { g: 'DStv', id: 'dstv-free', name: 'Free live channels', desc: 'Free live streams for a country (ZA, ZW, GB...).', fields: [T('country', 'Country code', { def: 'ZA' }), T('category', 'Category (optional)', { ph: 'news' }), T('q', 'Name (optional)')], submit: 'Find channels', run: get('/v1/dstv/free', 'json') },
  { g: 'Images', id: 'bg-edit', name: 'Photo background editor (owner only)', desc: 'Upload a photo or paste an image link. Cut out the background, or swap it for a colour, gradient, blur, shadow or an AI-generated scene.', fields: [{ k: 'file', label: 'Photo (upload)', type: 'file' }, T('url', 'Or image link', { ph: 'https://example.com/photo.jpg' }),
    S('op', 'What to do', [['remove', 'Remove background (transparent PNG)'], ['mask', 'Black and white mask'], ['color', 'Solid colour background'], ['gradient', 'Gradient background'], ['blur', 'Blur the background'], ['shadow', 'Add a shadow'], ['generate', 'AI-generated background']]),
    T('bgcolor', 'Colour (for solid colour)', { def: '#ffffff', show: v => v.op === 'color' }), T('top_color', 'Top colour', { def: '#ff7a5c', show: v => v.op === 'gradient' }), T('bottom_color', 'Bottom colour', { def: '#1a1a2e', show: v => v.op === 'gradient' }),
    { k: 'radius', label: 'Blur strength', type: 'number', def: 15, show: v => v.op === 'blur' }, T('prompt', 'Describe the new background', { ph: 'a sunny beach at sunset', show: v => v.op === 'generate' })],
    submit: 'Edit photo', run: async v => {
      const f = new FormData();
      if (v.file) f.append('file', v.file); else if (v.url) f.append('url', v.url); else throw new Error('Upload a photo or paste an image link first.');
      for (const k of ['bgcolor', 'top_color', 'bottom_color', 'radius', 'prompt']) if (v[k] !== '' && v[k] != null && ({ color: ['bgcolor'], gradient: ['top_color', 'bottom_color'], blur: ['radius'], generate: ['prompt'] }[v.op] || []).includes(k)) f.append(k, v[k]);
      const res = await api('/v1/bgremove/' + v.op, { method: 'POST', form: f, blob: true });
      return { kind: 'image', data: { blob: res.blob, name: v.op + '.png' } };
    } },
  { g: 'More', id: 'x-rmbg', name: 'Remove background', desc: 'Cut the background out of a picture. Transparent PNG.', fields: [T('url', 'Image URL', { ph: 'https://…/photo.jpg' })], submit: 'Remove', run: async v => { const r = await api('/v1/image/removebg?' + qs({ url: v.url }), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'no-background.png' } }; } },
  { g: 'More', id: 'x-rank', name: 'Rank card', desc: 'XP / level card for a member.', fields: [T('name', 'Name', { def: 'Sam' }), T('pic', 'Picture URL (optional)'), { k: 'level', label: 'Level', type: 'number', def: 12 }, { k: 'xp', label: 'XP', type: 'number', def: 740 }, { k: 'needed', label: 'XP needed', type: 'number', def: 1000 }, { k: 'rank', label: 'Rank #', type: 'number', def: 3 }, S('theme', 'Theme', [['dark', 'Dark'], ['aurora', 'Aurora']])], submit: 'Create card', run: async v => { const r = await api('/v1/cards/rank?' + qs(v), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'rank.png' } }; } },
  { g: 'More', id: 'x-quote', name: 'Quote card', desc: 'A quote on a picture card.', fields: [{ k: 'text', label: 'Quote', type: 'textarea' }, T('author', 'Author'), T('pic', 'Picture URL (optional)'), S('theme', 'Theme', [['dark', 'Dark'], ['light', 'Light']])], submit: 'Create card', run: async v => { const r = await api('/v1/cards/quote?' + qs(v), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'quote.png' } }; } },
  { g: 'More', id: 'x-wanted', name: 'Wanted poster', desc: 'Wanted poster with a reward.', fields: [T('name', 'Name', { def: 'Unknown' }), T('pic', 'Picture URL (optional)'), T('crime', 'Crime', { def: 'Too many puns' }), T('reward', 'Reward', { def: '$10,000' })], submit: 'Create poster', run: async v => { const r = await api('/v1/cards/wanted?' + qs(v), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'wanted.png' } }; } },
  { g: 'More', id: 'x-jail', name: 'Jail card', desc: 'Mugshot behind bars.', fields: [T('name', 'Name', { def: 'Unknown' }), T('pic', 'Picture URL (optional)'), T('crime', 'Crime', { def: 'Too many puns' }), T('sentence', 'Sentence', { def: '30 DAYS' }), T('cell', 'Cell', { def: 'A-12' })], submit: 'Create card', run: async v => { const r = await api('/v1/cards/jail?' + qs(v), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'jail.png' } }; } },
  { g: 'More', id: 'x-ytcard', name: 'YouTube card', desc: 'Now-playing style card from a YouTube link.', fields: [T('url', 'YouTube link', { ph: 'https://youtu.be/…' })], submit: 'Create card', run: async v => { const r = await api('/v1/cards/ytcard?' + qs({ url: v.url }), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'ytcard.png' } }; } },
  { g: 'More', id: 'x-tweet', name: 'Tweet mock-up', desc: 'Tweet-style image for mock-ups and design drafts.', fields: [T('name', 'Name', { def: 'Sam' }), T('username', 'Username', { def: 'sam' }), { k: 'text', label: 'Text', type: 'textarea' }, T('pic', 'Picture URL (optional)'), S('verified', 'Verified', [['false', 'No'], ['true', 'Yes']]), { k: 'likes', label: 'Likes', type: 'number', def: 120 }, S('theme', 'Theme', [['dim', 'Dim'], ['dark', 'Dark'], ['light', 'Light']])], submit: 'Create image', run: async v => { const r = await api('/v1/fake/tweet?' + qs(v), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'tweet.png' } }; } },
  { g: 'More', id: 'x-ytc', name: 'YouTube comment mock-up', desc: 'Comment-style image for mock-ups and design drafts.', fields: [T('name', 'Name', { def: 'Sam' }), { k: 'text', label: 'Comment', type: 'textarea' }, T('pic', 'Picture URL (optional)'), { k: 'likes', label: 'Likes', type: 'number', def: 42 }, T('time', 'Time', { def: '1 hour ago' })], submit: 'Create image', run: async v => { const r = await api('/v1/fake/ytcomment?' + qs(v), { blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'ytcomment.png' } }; } },
  { g: 'More', id: 'x-fun', name: 'Fun lines', desc: 'Joke, meme, roast, insult, compliment or flirt line.', fields: [S('kind', 'Kind', ['joke', 'meme', 'roast', 'insult', 'compliment', 'flirt'].map(x => [x, x]))], submit: 'Get one', run: async v => ({ kind: 'json', data: await api('/v1/fun/' + v.kind) }) },
  { g: 'Utilities', id: 'mail', name: 'Email check', desc: 'Checks format, mail server and disposable domains. Does not contact the mailbox.', fields: [T('email', 'Email address')], submit: 'Check', run: get('/v1/utils/email-validate') },
  { g: 'Utilities', id: 'dns', name: 'DNS lookup', desc: 'Records for a domain, plus whether SPF and DMARC are set.', fields: [T('domain', 'Domain', { ph: 'yourshop.com' })], submit: 'Look up', run: get('/v1/utils/dns') },
  { g: 'Utilities', id: 'cur', name: 'Currency', desc: 'Live exchange rates.', fields: [T('from', 'From', { def: 'USD' }), T('to', 'To', { def: 'EUR' }), { k: 'amount', label: 'Amount', type: 'number', def: 100 }], submit: 'Convert', run: get('/v1/utils/currency') },
  { g: 'Utilities', id: 'slug', name: 'Slug', desc: 'Turn a title into a URL slug.', fields: [T('text', 'Title')], submit: 'Make slug', run: post('/v1/utils/slug') },
  { g: 'Utilities', id: 'hash', name: 'Hash text', desc: 'MD5, SHA-1, SHA-256 or SHA-512 of any text.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, S('algo', 'Algorithm', ['sha256', 'sha512', 'sha1', 'md5'].map(x => [x, x]))], submit: 'Hash', run: async v => ({ kind: 'json', data: await api('/v1/utils/hash?' + qs({ algo: v.algo }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Utilities', id: 'uuid', name: 'UUID generator', desc: 'Random v4 UUIDs.', fields: [{ k: 'count', label: 'How many', type: 'number', def: 5 }], submit: 'Generate', run: get('/v1/utils/uuid') },

  { g: 'Files', id: 'files', name: 'Stored files', desc: 'Files you uploaded or downloaded. Downloads delete themselves after an hour.', fields: [{ k: 'file', label: 'Upload a file (optional)', type: 'file' }], submit: 'Show files',
    run: async v => { if (v.file) { const fd = new FormData(); fd.append('file', v.file); await api('/v1/files', { method: 'POST', form: fd }); } return { kind: 'files', data: null }; } },
  { g: 'Files', id: 'f-fetch', name: 'Save a link to files', desc: 'The server downloads the link and keeps it in Stored files.', fields: [T('url', 'File URL', { ph: 'https://…/file.pdf' }), T('filename', 'Save as (optional)')], submit: 'Save', run: post('/v1/download/fetch', v => ({ url: v.url, filename: v.filename || null })) },
  { g: 'Files', id: 'f-proxy', name: 'Download a link', desc: 'Fetch a remote file through Ladybug and save it to your device (nothing is stored).', fields: [T('url', 'File URL', { ph: 'https://…/file.pdf' })], submit: 'Download',
    run: async v => { const r = await api('/v1/download/proxy?' + qs({ url: v.url }), { blob: true }); saveBlob(r.blob, v.url.split('/').pop().split('?')[0] || 'download'); return { kind: 'json', data: { saved: true, size: r.blob.size, type: r.type } }; } },
  { g: 'Files', id: 'f-csv', name: 'JSON to CSV', desc: 'Paste a JSON array of objects, get a CSV file.', fields: [{ k: 'rows', label: 'Rows (JSON array)', type: 'textarea', ph: '[{"name":"Mug","price":12},{"name":"Cup","price":8}]' }, T('filename', 'File name', { def: 'export.csv' })], submit: 'Make CSV',
    run: async v => { let rows; try { rows = JSON.parse(v.rows); } catch { throw new Error('Rows must be valid JSON, like [{"a":1}]'); } const r = await api('/v1/export/csv', { method: 'POST', json: { rows, filename: v.filename || 'export.csv' }, blob: true }); saveBlob(r.blob, v.filename || 'export.csv'); return { kind: 'json', data: { saved: true, rows: rows.length, size: r.blob.size } }; } },

  { g: 'Dev tools', id: 'd-b64e', name: 'Base64 encode', desc: 'Encode text as Base64. Choose URL-safe for tokens and query strings.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, S('urlsafe', 'Alphabet', [['false', 'Standard'], ['true', 'URL-safe']])], submit: 'Encode', run: async v => ({ kind: 'json', data: await api('/v1/dev/base64/encode?' + qs({ urlsafe: v.urlsafe }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Dev tools', id: 'd-b64d', name: 'Base64 decode', desc: 'Decode Base64 back to text.', fields: [{ k: 'text', label: 'Base64', type: 'textarea' }, S('urlsafe', 'Alphabet', [['false', 'Standard'], ['true', 'URL-safe']])], submit: 'Decode', run: async v => ({ kind: 'json', data: await api('/v1/dev/base64/decode?' + qs({ urlsafe: v.urlsafe }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Dev tools', id: 'd-case', name: 'Case converter', desc: 'Convert text between camelCase, snake_case, kebab-case, CONSTANT and more.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, S('style', 'Style', ['camel', 'pascal', 'snake', 'kebab', 'constant', 'dot', 'upper', 'lower', 'title', 'sentence'].map(x => [x, x]))], submit: 'Convert', run: async v => ({ kind: 'json', data: await api('/v1/dev/case?' + qs({ style: v.style }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Dev tools', id: 'd-stats', name: 'Text statistics', desc: 'Word, character, sentence counts, reading time and top words.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }], submit: 'Analyse', run: post('/v1/dev/text-stats') },
  { g: 'Dev tools', id: 'd-json', name: 'JSON formatter', desc: 'Pretty-print or minify JSON, and see the parsed type.', fields: [{ k: 'text', label: 'JSON', type: 'textarea' }, { k: 'indent', label: 'Indent (0 = minify)', type: 'number', def: 2 }], submit: 'Format', run: async v => ({ kind: 'json', data: await api('/v1/dev/json/format?' + qs({ indent: v.indent }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Dev tools', id: 'd-color', name: 'Colour converter', desc: 'HEX to RGB/HSL with luminance and contrast ratios.', fields: [T('hex', 'HEX colour', { def: '#ff8800' })], submit: 'Convert', run: get('/v1/dev/color') },
  { g: 'Dev tools', id: 'd-ts', name: 'Timestamp', desc: 'Current epoch, ISO-8601 and calendar details.', fields: [], submit: 'Now', run: get('/v1/dev/timestamp') },
  { g: 'Dev tools', id: 'd-pw', name: 'Password generator', desc: 'Strong random passwords using the secrets module.', fields: [{ k: 'length', label: 'Length', type: 'number', def: 16 }, { k: 'count', label: 'How many', type: 'number', def: 1 }, S('symbols', 'Symbols', [['true', 'Yes'], ['false', 'No']]), S('digits', 'Digits', [['true', 'Yes'], ['false', 'No']])], submit: 'Generate', run: get('/v1/dev/password') },
  { g: 'Dev tools', id: 'd-lorem', name: 'Lorem ipsum', desc: 'Placeholder paragraphs for mock-ups.', fields: [{ k: 'paragraphs', label: 'Paragraphs', type: 'number', def: 1 }, { k: 'sentences', label: 'Sentences each', type: 'number', def: 4 }], submit: 'Generate', run: get('/v1/dev/lorem') },
  { g: 'Dev tools', id: 'd-base', name: 'Number base', desc: 'Convert an integer between bases 2 and 36.', fields: [T('value', 'Value', { def: '255' }), { k: 'from_base', label: 'From base', type: 'number', def: 10 }, { k: 'to_base', label: 'To base', type: 'number', def: 16 }], submit: 'Convert', run: get('/v1/dev/number-base') },
  { g: 'Dev tools', id: 'd-regex', name: 'Regex tester', desc: 'Test a regular expression and list the matches.', fields: [T('pattern', 'Pattern', { ph: '\\d+' }), { k: 'text', label: 'Text', type: 'textarea' }, S('ignore_case', 'Ignore case', [['false', 'No'], ['true', 'Yes']])], submit: 'Test', run: async v => ({ kind: 'json', data: await api('/v1/dev/regex?' + qs({ pattern: v.pattern, ignore_case: v.ignore_case }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Dev tools', id: 'd-jwt', name: 'JWT decoder', desc: 'Decode a JWT header and payload (signature is not verified).', fields: [{ k: 'token', label: 'Token', type: 'textarea' }], submit: 'Decode', run: get('/v1/dev/jwt/decode') },
  { g: 'Dev tools', id: 'd-rand', name: 'Random value', desc: 'Number, string, UUID, colour, coin, dice or a pick from a list.', fields: [S('type', 'Type', ['number', 'string', 'uuid', 'color', 'coin', 'dice', 'choice'].map(x => [x, x])), { k: 'minimum', label: 'Min (number)', type: 'number', def: 1 }, { k: 'maximum', label: 'Max (number)', type: 'number', def: 100 }, T('choices', 'Choices (comma separated)', { def: 'a,b,c' })], submit: 'Roll', run: get('/v1/dev/random') },
  { g: 'Dev tools', id: 'd-diff', name: 'Text diff', desc: 'Unified diff between two texts.', fields: [{ k: 'text', label: 'Original', type: 'textarea' }, { k: 'other', label: 'Changed', type: 'textarea' }, S('context', 'Context lines', [['3', '3'], ['1', '1'], ['5', '5'], ['0', '0']])], submit: 'Compare', run: async v => ({ kind: 'json', data: await api('/v1/dev/diff?' + qs({ other: v.other, context: v.context }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Dev tools', id: 'd-urle', name: 'URL encode', desc: 'Percent-encode text. Component mode also encodes / ? & =.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, S('component', 'Mode', [['true', 'Component'], ['false', 'Whole URL']])], submit: 'Encode', run: async v => ({ kind: 'json', data: await api('/v1/dev/url/encode?' + qs({ component: v.component }), { method: 'POST', json: { text: v.text } }) }) },
  { g: 'Dev tools', id: 'd-urld', name: 'URL decode', desc: 'Decode percent-encoded text.', fields: [{ k: 'text', label: 'Encoded text', type: 'textarea' }], submit: 'Decode', run: post('/v1/dev/url/decode', v => ({ text: v.text })) },
  { g: 'Dev tools', id: 'd-htmle', name: 'HTML escape', desc: 'Turn < > & and quotes into HTML entities.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }], submit: 'Escape', run: post('/v1/dev/html/escape', v => ({ text: v.text })) },
  { g: 'Dev tools', id: 'd-htmlu', name: 'HTML unescape', desc: 'Turn HTML entities back into characters.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }], submit: 'Unescape', run: post('/v1/dev/html/unescape', v => ({ text: v.text })) },
  { g: 'Dev tools', id: 'd-jsonv', name: 'JSON validator', desc: 'Check whether text is valid JSON and see where it breaks.', fields: [{ k: 'text', label: 'JSON', type: 'textarea' }], submit: 'Validate', run: post('/v1/dev/json/validate', v => ({ text: v.text })) },
  { g: 'Dev tools', id: 'd-tsc', name: 'Timestamp converter', desc: 'Epoch (seconds or ms) or ISO date to every common format.', fields: [T('value', 'Value', { def: '1767225600' })], submit: 'Convert', run: async v => ({ kind: 'json', data: await api('/v1/dev/timestamp/convert?' + qs({ value: v.value }), { method: 'POST' }) }) },

  { g: 'Web check', id: 'w-status', name: 'HTTP status', desc: 'Status code, redirect chain and response time for any URL.', fields: [URL_F()], submit: 'Check', run: get('/v1/web/status') },
  { g: 'Web check', id: 'w-head', name: 'Response headers', desc: 'All response headers plus a security-header score.', fields: [URL_F()], submit: 'Fetch', run: get('/v1/web/headers') },
  { g: 'Web check', id: 'w-robots', name: 'robots.txt', desc: 'Fetch and parse a site\u2019s robots.txt: sitemaps and rule counts.', fields: [URL_F()], submit: 'Fetch', run: get('/v1/web/robots') },
  { g: 'Web check', id: 'w-ssl', name: 'TLS certificate', desc: 'Issuer, validity dates, days left, SANs and TLS version for a host.', fields: [T('host', 'Host', { def: 'github.com' })], submit: 'Inspect', run: get('/v1/web/ssl') },

  { g: 'Jobs', id: 'j-search', name: 'Job search', desc: 'Search Remotive, Arbeitnow, Remote OK, Jobicy, The Muse and Himalayas at once. Merged, de-duplicated, newest first.', fields: [T('q', 'Keywords', { def: 'python developer' }), S('source', 'Source', ['all', 'remotive', 'arbeitnow', 'remoteok', 'jobicy', 'themuse', 'himalayas'].map(x => [x, x])), T('location', 'Location', { ph: 'Germany, Berlin, usa...' }), S('remote', 'Remote', [['', 'Any'], ['true', 'Remote only'], ['false', 'On-site only']]), T('job_type', 'Job type', { ph: 'full time, contract, internship' }), { k: 'min_salary', label: 'Min yearly salary', type: 'number' }, { k: 'days', label: 'Posted in last N days', type: 'number' }, { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Search jobs', run: get('/v1/jobs/search') },
  { g: 'Jobs', id: 'j-insights', name: 'Job market insights', desc: 'Openings, remote share, top skills, top hiring companies and published salary stats for a role.', fields: [T('q', 'Role or skill', { def: 'react developer' }), T('location', 'Location'), S('remote', 'Remote', [['', 'Any'], ['true', 'Remote only'], ['false', 'On-site only']])], submit: 'Analyse', run: get('/v1/jobs/insights') },
  { g: 'Jobs', id: 'j-hn', name: 'HN: Who is hiring?', desc: 'Posts from the latest Hacker News hiring thread.', fields: [T('q', 'Filter', { def: 'python' }), { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Find posts', run: get('/v1/jobs/hn-hiring') },
  { g: 'Jobs', id: 'j-cat', name: 'Job categories', desc: 'Valid category values for a job board.', fields: [S('source', 'Source', ['remotive', 'jobicy', 'themuse'].map(x => [x, x]))], submit: 'List', run: get('/v1/jobs/categories') },
  { g: 'Jobs', id: 'j-src', name: 'Job sources', desc: 'Which job boards are searched and what each supports.', fields: [], submit: 'Show sources', run: get('/v1/jobs/sources') },
  { g: 'Info', id: 'i-weather', name: 'Weather', desc: 'Current weather and a daily forecast for any city.', fields: [T('city', 'City', { def: 'Cape Town' }), S('units', 'Units', [['metric', 'Metric'], ['imperial', 'Imperial']]), { k: 'days', label: 'Forecast days', type: 'number', def: 3 }], submit: 'Get weather', run: get('/v1/info/weather') },
  { g: 'Info', id: 'i-geo', name: 'Geocode', desc: 'Place name to coordinates, country, timezone and population.', fields: [T('q', 'Place', { def: 'Johannesburg' })], submit: 'Look up', run: get('/v1/info/geocode') },
  { g: 'Info', id: 'i-hol', name: 'Public holidays', desc: 'Public holidays for a country and year.', fields: [T('country', 'Country code', { def: 'ZA' }), { k: 'year', label: 'Year', type: 'number', def: 2026 }, S('upcoming', 'Only upcoming', [['false', 'No'], ['true', 'Yes']])], submit: 'List', run: get('/v1/info/holidays') },
  { g: 'Info', id: 'i-crypto', name: 'Crypto prices', desc: 'Spot prices with 24h change (CoinGecko ids, comma separated).', fields: [T('ids', 'Coins', { def: 'bitcoin,ethereum' }), T('vs', 'Currencies', { def: 'usd,eur' })], submit: 'Get prices', run: get('/v1/info/crypto') },
  { g: 'Info', id: 'i-wiki', name: 'Wikipedia', desc: 'Summary of a Wikipedia article.', fields: [T('q', 'Topic', { def: 'Nelson Mandela' }), T('lang', 'Language', { def: 'en' })], submit: 'Summarise', run: get('/v1/info/wiki') },
  { g: 'Info', id: 'i-books', name: 'Book search', desc: 'Search Open Library by title, author or ISBN.', fields: [T('q', 'Query', { def: 'dune' }), { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Search', run: get('/v1/info/books') },
  { g: 'Info', id: 'i-hn', name: 'Hacker News', desc: 'Top, new, best, ask, show or job stories.', fields: [S('kind', 'List', ['top', 'new', 'best', 'ask', 'show', 'job'].map(x => [x, x])), { k: 'limit', label: 'How many', type: 'number', def: 15 }], submit: 'Fetch', run: get('/v1/info/hn') },
  { g: 'Info', id: 'i-ip', name: 'IP lookup', desc: 'Location, ISP and timezone of a public IP address.', fields: [T('ip', 'IP address', { def: '8.8.8.8' })], submit: 'Look up', run: get('/v1/info/ip') },
  { g: 'Info', id: 'i-dict', name: 'Dictionary', desc: 'Definitions, pronunciation, examples, synonyms, antonyms and rhymes for an English word.', fields: [T('word', 'Word', { def: 'serendipity' })], submit: 'Define', run: get('/v1/info/dictionary', 'dict') },
  { g: 'Info', id: 'i-trivia', name: 'Trivia', desc: 'Random quiz questions. Wait a few seconds between draws.', fields: [{ k: 'amount', label: 'Questions', type: 'number', def: 5 }, S('category', 'Category', [['', 'Any'], ...['general', 'books', 'film', 'music', 'tv', 'games', 'science', 'computers', 'math', 'mythology', 'sports', 'geography', 'history', 'politics', 'art', 'animals', 'vehicles', 'anime', 'cartoons'].map(x => [x, x])]), S('difficulty', 'Difficulty', [['', 'Any'], ['easy', 'Easy'], ['medium', 'Medium'], ['hard', 'Hard']]), S('type', 'Type', [['', 'Any'], ['multiple', 'Multiple choice'], ['boolean', 'True / false']])], submit: 'Get questions', run: get('/v1/info/trivia', 'trivia') },
  { g: 'Info', id: 'i-song', name: 'Song search', desc: 'Artist, album, cover art, 30-second preview, release date and store links.', fields: [T('q', 'Song or artist', { ph: 'blinding lights weeknd' }), { k: 'limit', label: 'Results', type: 'number', def: 5 }], submit: 'Search songs', run: get('/v1/info/song', 'song') },
  { g: 'Info', id: 'i-time', name: 'Local time & sun', desc: 'Current time, UTC offset, daylight saving, sunrise and sunset for a city.', fields: [T('city', 'City', { def: 'Johannesburg' })], submit: 'Get time', run: get('/v1/info/time', 'time') },
  { g: 'Account', id: 'acc-usage', name: 'My usage', desc: 'Requests used today and left on your key.', fields: [], submit: 'Check usage', run: get('/v1/account/usage') },
  { g: 'Account', id: 'acc-store', name: 'Storage status (admin)', desc: 'MongoDB connection and where the YouTube cookies come from. Needs the admin key in the key box at the top.', fields: [], submit: 'Check', run: get('/v1/admin/storage') },
  { g: 'Account', id: 'acc-cookies', name: 'Save YouTube cookies (admin)', desc: 'Replace the server\u2019s YouTube cookies without a redeploy. Needs the admin key in the key box at the top; stored in MongoDB.', fields: [{ k: 'text', label: 'cookies.txt contents', type: 'textarea' }], submit: 'Save cookies', run: async v => ({ kind: 'json', data: await api('/v1/admin/cookies', { method: 'PUT', json: { text: v.text } }) }) },
  { g: 'Account', id: 'acc-dl', name: 'Downloader status', desc: 'Is the media downloader healthy? Cookies, PO-token and backend state.', fields: [], submit: 'Check status', run: get('/v1/media/status') },
  { g: 'Account', id: 'acc-diag', name: 'Downloader diagnose', desc: 'Test a YouTube link end to end and see where it fails.', fields: [T('url', 'Test link', { def: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' })], submit: 'Diagnose', run: get('/v1/media/diagnose') },
  { g: 'Account', id: 'acc-probe', name: 'YouTube probe', desc: 'Raw request with and without cookies, with a verdict.', fields: [T('url', 'Test link', { def: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' })], submit: 'Probe', run: get('/v1/media/probe') },
  { g: 'YouTube Scraper API', id: 'ysa-search', name: 'Search', desc: 'Organic results and ads for a YouTube search, from YouTube Scraper API. Used first by Search YouTube when yt-dlp is blocked.', fields: [T('query', 'Search', { def: 'lofi beats', ph: 'lofi beats' })], submit: 'Search', run: get('/v1/ysa/search') },
  { g: 'YouTube Scraper API', id: 'ysa-video', name: 'Video', desc: 'Title, description, views, likes, duration, tags, category, channel and related videos.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' })], submit: 'Get video', run: get('/v1/ysa/video') },
  { g: 'YouTube Scraper API', id: 'ysa-transcript', name: 'Transcript', desc: 'Timed segments and full text for a video, with the available caption languages.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' }), S('format', 'Return', [['both', 'Segments and text'], ['segments', 'Timed segments'], ['text', 'Text only']]), S('units', 'Time unit', [['seconds', 'Seconds'], ['ms', 'Milliseconds']])], submit: 'Get transcript', run: get('/v1/ysa/transcript') },
  { g: 'YouTube Scraper API', id: 'ysa-channel', name: 'Channel', desc: 'Channel details and its latest videos. Pass the next page token to keep paging.', fields: [T('channel', 'Handle, id or link', { ph: '@mkbhd' }), T('page_token', 'Page token (optional)')], submit: 'Get channel', run: get('/v1/ysa/channel') },
  { g: 'YouTube Scraper API', id: 'ysa-playlist', name: 'Playlist', desc: 'Ordered video list with titles, links and view counts.', fields: [T('url', 'Playlist link or id', { ph: 'https://www.youtube.com/playlist?list=…' })], submit: 'Get playlist', run: get('/v1/ysa/playlist') },
  { g: 'YouTube Scraper API', id: 'ysa-comments', name: 'Comments', desc: 'Top or newest comments with likes and reply counts.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' }), S('sort', 'Order', [['top', 'Top'], ['newest', 'Newest']])], submit: 'Get comments', run: get('/v1/ysa/comments') },
  { g: 'YouTube Scraper API', id: 'ysa-shorts', name: 'Shorts', desc: 'Metadata for one YouTube Short.', fields: [T('id', 'Short link or id', { ph: 'YA_kX8hu1gg' })], submit: 'Get Short', run: get('/v1/ysa/shorts') },
  { g: 'YouTube Scraper API', id: 'ysa-email', name: 'Channel contacts', desc: 'Public business emails and links from a channel description.', fields: [T('channel', 'Handle, id or link', { ph: '@MrBeast' })], submit: 'Find contacts', run: get('/v1/ysa/email') },
  { g: 'YouTube Scraper API', id: 'ysa-status', name: 'Key status', desc: 'Whether the YouTube Scraper API key is loaded and usable. Costs no credits.', fields: [], submit: 'Check key', run: get('/v1/ysa/status') },
  { g: 'YT-API', id: 'yr-search', name: 'Search', desc: 'Videos, channels and playlists for a query, with duration, type and date filters. Page with the continuation token.', fields: [T('query', 'Search', { def: 'lofi beats', ph: 'lofi beats' }), S('type', 'Type', [['', 'Any'], ['video', 'Videos'], ['channel', 'Channels'], ['playlist', 'Playlists'], ['movie', 'Movies'], ['show', 'Shows']]), S('duration', 'Length', [['', 'Any'], ['short', 'Under 4 min'], ['medium', '4 to 20 min'], ['long', 'Over 20 min']]), S('upload_date', 'Uploaded', [['', 'Any time'], ['hour', 'Last hour'], ['day', 'Today'], ['week', 'This week'], ['month', 'This month'], ['year', 'This year']]), S('sort_by', 'Sort', [['', 'Relevance'], ['date', 'Upload date'], ['views', 'View count'], ['rating', 'Rating']]), T('token', 'Next page token', { ph: 'continuation from a previous result' })], submit: 'Search', run: get('/v1/ytrapid/search') },
  { g: 'YT-API', id: 'yr-suggest', name: 'Search suggestions', desc: 'Auto-complete suggestions for a partial query.', fields: [T('query', 'Start typing', { def: 'how to', ph: 'how to' })], submit: 'Suggest', run: get('/v1/ytrapid/suggest') },
  { g: 'YT-API', id: 'yr-video', name: 'Video', desc: 'Title, description, views, likes, duration, keywords, channel and thumbnails.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' })], submit: 'Get video', run: get('/v1/ytrapid/video') },
  { g: 'YT-API', id: 'yr-transcript', name: 'Transcript', desc: 'Timed transcript segments. Pick a language code to get a specific track.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' }), T('lang', 'Language code', { ph: 'en' })], submit: 'Get transcript', run: get('/v1/ytrapid/transcript') },
  { g: 'YT-API', id: 'yr-subtitles', name: 'Subtitle tracks', desc: 'Every caption track of a video with a download link per language.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' })], submit: 'List tracks', run: get('/v1/ytrapid/subtitles') },
  { g: 'YT-API', id: 'yr-comments', name: 'Comments', desc: 'Top or newest comments with likes and reply counts.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' }), S('sort_by', 'Order', [['', 'Top'], ['newest', 'Newest']])], submit: 'Get comments', run: get('/v1/ytrapid/comments') },
  { g: 'YT-API', id: 'yr-related', name: 'Related videos', desc: 'Videos YouTube suggests next to a video.', fields: [T('id', 'Video link or id', { ph: 'dQw4w9WgXcQ' })], submit: 'Get related', run: get('/v1/ytrapid/related') },
  { g: 'YT-API', id: 'yr-shorts', name: 'Short', desc: 'Metadata for one YouTube Short.', fields: [T('id', 'Short link or id', { ph: 'jOcyYhsc1mA' })], submit: 'Get Short', run: get('/v1/ytrapid/shorts') },
  { g: 'YT-API', id: 'yr-channel', name: 'Channel', desc: 'Title, description, subscribers, country and links. Accepts a channel id (UC...), an @handle or a channel link.', fields: [T('id', 'Channel id, @handle or link', { def: '@TED', ph: '@TED' })], submit: 'Get channel', run: get('/v1/ytrapid/channel') },
  { g: 'YT-API', id: 'yr-chvideos', name: 'Channel videos', desc: 'Latest, popular or oldest videos of a channel.', fields: [T('id', 'Channel id, @handle or link', { def: '@TED', ph: '@TED' }), S('sort_by', 'Sort', [['', 'Newest'], ['popular', 'Popular'], ['oldest', 'Oldest']])], submit: 'Get videos', run: get('/v1/ytrapid/channel/videos') },
  { g: 'YT-API', id: 'yr-chshorts', name: 'Channel Shorts', desc: 'Shorts published by a channel.', fields: [T('id', 'Channel id, @handle or link', { ph: '@MrBeast' })], submit: 'Get Shorts', run: get('/v1/ytrapid/channel/shorts') },
  { g: 'YT-API', id: 'yr-chplaylists', name: 'Channel playlists', desc: 'Playlists created by a channel.', fields: [T('id', 'Channel id, @handle or link', { ph: '@TED' })], submit: 'Get playlists', run: get('/v1/ytrapid/channel/playlists') },
  { g: 'YT-API', id: 'yr-chlive', name: 'Channel live streams', desc: 'Live and past streams of a channel.', fields: [T('id', 'Channel id, @handle or link', { ph: '@NASA' })], submit: 'Get streams', run: get('/v1/ytrapid/channel/livestreams') },
  { g: 'YT-API', id: 'yr-chcommunity', name: 'Channel community posts', desc: 'Text and image posts from the Community tab.', fields: [T('id', 'Channel id, @handle or link', { ph: '@TED' })], submit: 'Get posts', run: get('/v1/ytrapid/channel/community') },
  { g: 'YT-API', id: 'yr-playlist', name: 'Playlist', desc: 'Playlist details and its videos.', fields: [T('id', 'Playlist link or id', { ph: 'PLMC9KNkIncKseYxDN2niH6glGRWKsLtde' })], submit: 'Get playlist', run: get('/v1/ytrapid/playlist') },
  { g: 'YT-API', id: 'yr-trending', name: 'Trending', desc: 'What is trending now, by country and category.', fields: [T('geo', 'Country code', { def: 'US', ph: 'US' }), S('type', 'Category', [['', 'Now'], ['music', 'Music'], ['games', 'Gaming'], ['movies', 'Movies']])], submit: 'Get trending', run: get('/v1/ytrapid/trending') },
  { g: 'YT-API', id: 'yr-hashtag', name: 'Hashtag', desc: 'Videos for a hashtag.', fields: [T('tag', 'Hashtag', { def: 'viral', ph: 'viral' })], submit: 'Search hashtag', run: get('/v1/ytrapid/hashtag') },
  { g: 'YT-API', id: 'yr-resolve', name: 'Resolve link', desc: 'Turn a YouTube URL or @handle into its channel, video or playlist id.', fields: [T('url', 'Link or @handle', { def: 'https://www.youtube.com/@TED', ph: 'https://www.youtube.com/@TED' })], submit: 'Resolve', run: get('/v1/ytrapid/resolve') },
  { g: 'YT-API', id: 'yr-status', name: 'Key status', desc: 'Whether the YT-API key is loaded and usable, plus the route list. Costs no quota.', fields: [], submit: 'Check key', run: get('/v1/ytrapid/status') },

  /* ---- Bible (NIV) ---- */
  { g: 'Bible', id: 'bible-verse', name: 'Bible verse (NIV)', desc: 'One verse. Book can be a name, an abbreviation or a number from 1 to 66.', fields: [T('book', 'Book', { def: 'John', ph: 'John, Gen, 43' }), { k: 'chapter', label: 'Chapter', type: 'number', def: 3 }, { k: 'verse', label: 'Verse', type: 'number', def: 16 }], submit: 'Get verse', run: get('/v1/bible/verse') },
  { g: 'Bible', id: 'bible-chapter', name: 'Bible chapter (NIV)', desc: 'A whole chapter, or a range of verses inside it.', fields: [T('book', 'Book', { def: 'Psalms' }), { k: 'chapter', label: 'Chapter', type: 'number', def: 23 }, { k: 'from', label: 'From verse', type: 'number', def: 1 }, { k: 'to', label: 'To verse (blank = end)', type: 'number' }], submit: 'Get chapter', run: get('/v1/bible/chapter') },
  { g: 'Bible', id: 'bible-random', name: 'Random verse', desc: 'A random NIV verse.', fields: [], submit: 'Surprise me', run: get('/v1/bible/random') },
  { g: 'Bible', id: 'bible-books', name: 'Books of the Bible', desc: 'All 66 books with their numbers and abbreviations.', fields: [], submit: 'List books', run: get('/v1/bible/books') },
  { g: 'Bible', id: 'bible-status', name: 'Bible status', desc: 'Key pool and quota for the Bible service. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/bible/status') },

  /* ---- Genius lyrics (owner only) ---- */
  /* ---- Study Bible (owner only) ---- */
  { g: 'Study Bible', id: 'sb-passage', name: 'Passage (KJV, owner only)', desc: 'A chapter or a verse range. Book can be a name or an abbreviation. The provider only returns the KJV text.', fields: [T('book', 'Book', { def: 'John', ph: 'John, 1 Cor, Ps' }), { k: 'chapter', label: 'Chapter', type: 'number', def: 3 }, { k: 'verse_start', label: 'From verse (blank = whole chapter)', type: 'number', def: 16 }, { k: 'verse_end', label: 'To verse', type: 'number', def: 17 }], submit: 'Get passage', run: get('/v1/studybible/passage') },
  { g: 'Study Bible', id: 'sb-search', name: 'Search the Bible (owner only)', desc: 'Find verses by words, or by the exact phrase.', fields: [T('q', 'Words or phrase', { def: 'Melchizedek priest' }), S('exact', 'Match', [['false', 'Any of the words'], ['true', 'Exact phrase']])], submit: 'Search', run: get('/v1/studybible/search') },
  { g: 'Study Bible', id: 'sb-strongs', name: "Strong's lexicon (owner only)", desc: "Original word, Strong's, Mounce and Thayer definitions. Use G for Greek and H for Hebrew.", fields: [T('numbers', "Strong's numbers", { def: 'G4931', ph: 'G4931, H430' })], submit: 'Look up', run: get('/v1/studybible/strongs') },
  { g: 'Study Bible', id: 'sb-strongs-verses', name: "Verses with a Strong's number (owner only)", desc: 'Every verse that uses one original word.', fields: [T('number', "Strong's number", { def: 'G4931' }), S('include_lxx', 'Include Septuagint', [['true', 'Yes'], ['false', 'No']])], submit: 'Find verses',
    run: async v => ({ kind: 'json', data: await api('/v1/studybible/strongs/' + encodeURIComponent(String(v.number || '').trim()) + '/verses?' + qs({ include_lxx: v.include_lxx })) }) },
  { g: 'Study Bible', id: 'sb-place', name: 'Bible place (owner only)', desc: 'Encyclopedia article for a place id, or the verses that mention it.', fields: [{ k: 'place_id', label: 'Place id', type: 'number', def: 2 }, S('verses', 'Show', [['false', 'Article'], ['true', 'Verses that mention it']])], submit: 'Get place',
    run: async v => ({ kind: 'json', data: await api('/v1/studybible/place/' + encodeURIComponent(v.place_id || 1) + '?' + qs({ verses: v.verses })) }) },
  { g: 'Study Bible', id: 'sb-daily', name: 'Daily passage (owner only)', desc: 'Today’s passage.', fields: [], submit: 'Show', run: get('/v1/studybible/daily') },
  { g: 'Study Bible', id: 'sb-books', name: 'Books (owner only)', desc: 'All 66 books with abbreviations and chapter counts.', fields: [], submit: 'List books', run: get('/v1/studybible/books') },
  { g: 'Study Bible', id: 'sb-status', name: 'Study Bible status', desc: 'Key pool and quota. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/studybible/status') },

  { g: 'Genius', id: 'gn-lyrics', name: 'Lyrics by song name (owner only)', desc: 'Type a song and artist, or paste a Genius song id, and get the lyrics.', fields: [T('q', 'Song and artist', { def: 'Blinding Lights The Weeknd' }), T('id', 'Or Genius song id (optional)', { ph: '4558255' })], submit: 'Get lyrics',
    run: async v => { const d = await api('/v1/genius/lyrics?' + qs({ q: v.id ? '' : v.q, id: v.id, text_format: 'plain' })); return { kind: 'lyrics', data: { ...d, lyrics: d.plain } }; } },
  { g: 'Genius', id: 'gn-search', name: 'Search songs (owner only)', desc: 'Songs, artists and albums on Genius, with their ids.', fields: [T('q', 'Search', { def: 'Adele' }), { k: 'per_page', label: 'How many', type: 'number', def: 5 }, S('songs_only', 'Songs only', [['true', 'Yes'], ['false', 'No, include everything']])], submit: 'Search', run: get('/v1/genius/search') },
  { g: 'Genius', id: 'gn-song', name: 'Song details (owner only)', desc: 'Title, artist, album and release date for a Genius song id.', fields: [T('id', 'Song id', { ph: '4558255' })], submit: 'Get song', run: get('/v1/genius/song') },
  { g: 'Genius', id: 'gn-rec', name: 'Similar songs (owner only)', desc: 'Songs Genius recommends after this one.', fields: [T('id', 'Song id', { ph: '4558255' }), { k: 'per_page', label: 'How many', type: 'number', def: 5 }], submit: 'Recommend', run: get('/v1/genius/recommendations') },
  { g: 'Genius', id: 'gn-artist', name: 'Artist (owner only)', desc: 'Artist profile and their songs.', fields: [T('id', 'Artist id', { ph: '1177' }), S('songs', 'Include songs', [['true', 'Yes'], ['false', 'No']]), { k: 'per_page', label: 'Songs per page', type: 'number', def: 10 }], submit: 'Get artist', run: get('/v1/genius/artist') },
  { g: 'Genius', id: 'gn-album', name: 'Album (owner only)', desc: 'Album details for a Genius album id.', fields: [T('id', 'Album id', { ph: '1234' })], submit: 'Get album', run: get('/v1/genius/album') },
  { g: 'Genius', id: 'gn-chart', name: 'Genius chart (owner only)', desc: 'Top songs by day, week, month or all time.', fields: [S('time_period', 'Period', [['day', 'Day'], ['week', 'Week'], ['month', 'Month'], ['all_time', 'All time']]), T('chart_genre', 'Genre', { def: 'all' }), { k: 'per_page', label: 'How many', type: 'number', def: 20 }], submit: 'Show chart', run: get('/v1/genius/chart') },
  { g: 'Genius', id: 'gn-status', name: 'Genius status', desc: 'Key pool and quota for Genius. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/genius/status') },

  /* ---- ChatGPT-42 (owner only) ---- */
  { g: 'ChatGPT-42', id: 'c42-chat', name: 'Chat (owner only)', desc: 'gpt-4o, gpt-5, gpt-4, deepseek-r1, llama-3.3-70b and more through one subscription.', fields: [{ k: 'prompt', label: 'Message', type: 'textarea', ph: 'Ask anything' }, T('model', 'Model', { def: 'gpt-4o' }), T('system', 'System prompt (optional)'), S('web_access', 'Web access', [['false', 'Off'], ['true', 'On']])], submit: 'Send',
    run: async v => { const fd = new FormData(); fd.append('prompt', v.prompt || ''); fd.append('model', v.model || 'gpt-4o'); if (v.system) fd.append('system', v.system); fd.append('web_access', v.web_access || 'false'); return { kind: 'text', data: await api('/v1/chatgpt42/chat', { method: 'POST', form: fd }) }; } },
  { g: 'ChatGPT-42', id: 'c42-models', name: 'Models (owner only)', desc: 'Model names you can pass to Chat.', fields: [], submit: 'List models', run: get('/v1/chatgpt42/models') },
  { g: 'ChatGPT-42', id: 'c42-image', name: 'Image (owner only)', desc: 'Generate an image from a prompt.', fields: [{ k: 'prompt', label: 'Prompt', type: 'textarea', ph: 'A ladybug on a leaf, macro photo' }, { k: 'width', label: 'Width', type: 'number', def: 1024 }, { k: 'height', label: 'Height', type: 'number', def: 1024 }], submit: 'Generate',
    run: async v => { const fd = new FormData(); fd.append('prompt', v.prompt || ''); fd.append('width', String(v.width || 1024)); fd.append('height', String(v.height || 1024)); const d = await api('/v1/chatgpt42/image', { method: 'POST', form: fd }); return { kind: 'c42image', data: d }; } },
  { g: 'ChatGPT-42', id: 'c42-speech', name: 'Text to speech (owner only)', desc: 'Turn text into spoken audio.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, T('voice', 'Voice', { def: 'en-US-AriaNeural' }), { k: 'speed', label: 'Speed', type: 'number', def: 1 }], submit: 'Speak',
    run: async v => { const fd = new FormData(); fd.append('text', v.text || ''); fd.append('voice', v.voice || 'en-US-AriaNeural'); fd.append('speed', String(v.speed || 1)); const d = await api('/v1/chatgpt42/speech', { method: 'POST', form: fd }); return { kind: 'c42audio', data: d }; } },
  { g: 'ChatGPT-42', id: 'c42-transcribe', name: 'Transcribe audio (owner only)', desc: 'Upload a voice note or recording and get the text.', fields: [{ k: 'file', label: 'Audio file', type: 'file' }], submit: 'Transcribe',
    run: async v => { const fd = new FormData(); if (v.file) fd.append('file', v.file); return { kind: 'text', data: await api('/v1/chatgpt42/transcribe', { method: 'POST', form: fd }) }; } },
  { g: 'ChatGPT-42', id: 'c42-humanize', name: 'Humanize text (owner only)', desc: 'Rewrite AI-sounding text so it reads like a person wrote it.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }], submit: 'Humanize',
    run: async v => { const fd = new FormData(); fd.append('text', v.text || ''); return { kind: 'text', data: await api('/v1/chatgpt42/humanize', { method: 'POST', form: fd }) }; } },
  { g: 'ChatGPT-42', id: 'c42-status', name: 'ChatGPT-42 status', desc: 'Key pool and quota. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/chatgpt42/status') },

  /* ---- Movies & TV: where to stream (owner only) ---- */
  { g: 'Movies', id: 'mv-where', name: 'Where to watch (owner only)', desc: 'Type a movie or show and see which services stream, rent or sell it in your country.', fields: [T('title', 'Title', { def: 'Inception' }), T('country', 'Country code', { def: 'us', ph: 'us, gb, hu, za' }), S('show_type', 'Type', [['', 'Movies and series'], ['movie', 'Movies'], ['series', 'Series']])], submit: 'Find it', run: get('/v1/movies/where') },
  { g: 'Movies', id: 'mv-search', name: 'Search by title (owner only)', desc: 'Full details for every match: cast, rating, genres, poster and streaming options.', fields: [T('title', 'Title', { def: 'Man of Steel' }), T('country', 'Country code', { def: 'us' }), S('slim', 'Result size', [['true', 'Short'], ['false', 'Everything']])], submit: 'Search', run: get('/v1/movies/search') },
  { g: 'Movies', id: 'mv-show', name: 'One show by id (owner only)', desc: 'IMDb id (tt1375666) or TMDB id (movie/27205, tv/1396).', fields: [T('show_id', 'Show id', { def: 'tt1375666' }), T('country', 'Country code', { def: 'us' })], submit: 'Get show',
    run: async v => ({ kind: 'json', data: await api('/v1/movies/show/' + encodeURI(String(v.show_id || '').trim()) + '?' + qs({ country: v.country, slim: 'true' })) }) },
  { g: 'Movies', id: 'mv-discover', name: 'Discover (owner only)', desc: 'Filter the whole catalogue by service, genre, rating and year.', fields: [T('country', 'Country code', { def: 'us' }), T('catalogs', 'Services (comma list)', { def: 'netflix', ph: 'netflix, prime, disney' }), T('genres', 'Genres (comma list)', { ph: 'comedy, scifi' }), S('show_type', 'Type', [['', 'Any'], ['movie', 'Movies'], ['series', 'Series']]), S('order_by', 'Order by', [['popularity_1year', 'Popular this year'], ['rating', 'Rating'], ['release_date', 'Newest'], ['popularity_1week', 'Popular this week']]), { k: 'rating_min', label: 'Min rating (0-100)', type: 'number' }, { k: 'year_min', label: 'From year', type: 'number' }], submit: 'Discover', run: get('/v1/movies/discover') },
  { g: 'Movies', id: 'mv-top', name: 'Top 10 on a service (owner only)', desc: 'What is trending right now on Netflix, Prime, Disney and others.', fields: [T('country', 'Country code', { def: 'us' }), T('service', 'Service', { def: 'netflix', ph: 'netflix, prime, disney, hbo' }), S('show_type', 'Type', [['', 'Any'], ['movie', 'Movies'], ['series', 'Series']])], submit: 'Show top 10', run: get('/v1/movies/top') },
  { g: 'Movies', id: 'mv-changes', name: 'New and leaving soon (owner only)', desc: 'What a service just added, removed or is about to lose.', fields: [T('country', 'Country code', { def: 'us' }), T('service', 'Service', { def: 'netflix' }), S('change_type', 'Change', [['new', 'Newly added'], ['upcoming', 'Coming soon'], ['expiring', 'Leaving soon'], ['removed', 'Removed'], ['updated', 'Updated']]), S('type', 'Type', [['', 'Any'], ['movie', 'Movies'], ['series', 'Series']])], submit: 'Show changes', run: get('/v1/movies/changes') },
  { g: 'Movies', id: 'mv-countries', name: 'Countries and services (owner only)', desc: 'Every supported country and the streaming services in it.', fields: [], submit: 'List', run: get('/v1/movies/countries') },
  { g: 'Movies', id: 'mv-genres', name: 'Genres (owner only)', desc: 'Genre ids you can use in Discover.', fields: [], submit: 'List genres', run: get('/v1/movies/genres') },
  { g: 'Movies', id: 'mv-status', name: 'Movies status', desc: 'Key pool and quota for the Movies service. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/movies/status') },

  /* ---- IMDb (owner only) ---- */
  { g: 'IMDb', id: 'im-search', name: 'Search IMDb (owner only)', desc: 'Movies, series and people, with their IMDb ids.', fields: [T('q', 'Search', { def: 'Man of Steel' })], submit: 'Search', run: get('/v1/imdb/search') },
  { g: 'IMDb', id: 'im-title', name: 'Title summary (owner only)', desc: 'Rating, votes, Metascore, plot, runtime, certificate and poster for an IMDb id.', fields: [T('tt', 'Title id', { def: 'tt0770828', ph: 'tt0770828' })], submit: 'Get title',
    run: async v => ({ kind: 'json', data: await api('/v1/imdb/title/' + encodeURIComponent(String(v.tt || '').trim())) }) },
  { g: 'IMDb', id: 'im-section', name: 'Title page section (owner only)', desc: 'Cast, reviews, trivia, quotes, awards, box office, parents guide and more for one title.', fields: [T('tt', 'Title id', { def: 'tt0770828' }), S('section', 'Section', [['cast', 'Top cast and crew'], ['full-cast', 'Full cast'], ['reviews', 'User reviews'], ['critic-reviews', 'Critic reviews'], ['trivia', 'Trivia'], ['quotes', 'Quotes'], ['goofs', 'Goofs'], ['awards', 'Awards summary'], ['box-office', 'Box office'], ['similar', 'More like this'], ['parents-guide', 'Parents guide'], ['release-dates', 'Release dates'], ['keywords', 'Keywords'], ['images', 'Images'], ['seasons', 'Seasons'], ['episodes', 'Episodes (needs season)'], ['plot', 'Plot'], ['taglines', 'Taglines']]), { k: 'season', label: 'Season (episodes only)', type: 'number' }, { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Get section',
    run: async v => ({ kind: 'json', data: await api('/v1/imdb/title/' + encodeURIComponent(String(v.tt || '').trim()) + '/' + v.section + '?' + qs({ season: v.season, limit: v.limit })) }) },
  { g: 'IMDb', id: 'im-name', name: 'Person (owner only)', desc: 'Biography, known-for titles, awards, trivia and more for an IMDb name id.', fields: [T('nm', 'Person id', { def: 'nm0000138', ph: 'nm0000138' }), S('section', 'Section', [['bio', 'Biography'], ['known-for', 'Known for'], ['awards-summary', 'Awards summary'], ['trivia', 'Trivia'], ['quotes', 'Quotes'], ['spouses', 'Spouses'], ['jobs', 'Jobs'], ['images', 'Images']])], submit: 'Get person',
    run: async v => ({ kind: 'json', data: await api('/v1/imdb/name/' + encodeURIComponent(String(v.nm || '').trim()) + '/' + v.section) }) },
  { g: 'IMDb', id: 'im-chart', name: 'Charts (owner only)', desc: 'IMDb Top 250 and other rankings.', fields: [S('chart', 'Chart', [['top250', 'Top 250 movies'], ['TOP_250_TV', 'Top 250 TV'], ['TOP_250_ENGLISH', 'Top 250 English'], ['BOTTOM_100', 'Bottom 100'], ['MOVIEMETER', 'Popular movies'], ['TVMETER', 'Popular TV']]), { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Show chart',
    run: async v => ({ kind: 'json', data: await api('/v1/imdb/charts/' + encodeURIComponent(v.chart || 'top250') + '?' + qs({ limit: v.limit })) }) },
  { g: 'IMDb', id: 'im-popular', name: 'Popular now (owner only)', desc: 'Most popular titles on IMDb right now.', fields: [S('type', 'Type', [['ALL', 'All'], ['MOVIE', 'Movies'], ['TV', 'TV']]), { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Show', run: get('/v1/imdb/popular') },
  { g: 'IMDb', id: 'im-soon', name: 'Coming soon (owner only)', desc: 'Upcoming releases.', fields: [S('type', 'Type', [['MOVIE', 'Movies'], ['TV', 'TV']]), { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Show', run: get('/v1/imdb/coming-soon') },
  { g: 'IMDb', id: 'im-news', name: 'Entertainment news (owner only)', desc: 'Latest IMDb news by category.', fields: [S('category', 'Category', [['TOP', 'Top'], ['MOVIE', 'Movies'], ['TV', 'TV'], ['CELEBRITY', 'Celebrity'], ['INDIE', 'Indie']]), { k: 'limit', label: 'How many', type: 'number', def: 10 }], submit: 'Show news', run: get('/v1/imdb/news') },
  { g: 'IMDb', id: 'im-status', name: 'IMDb status', desc: 'Key pool and quota for IMDb. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/imdb/status') },

  /* ---- DeepSeek V3 (owner only) ---- */
  { g: 'DeepSeek', id: 'ds-chat', name: 'DeepSeek V3 chat (owner only)', desc: 'Ask DeepSeek V3. The RapidAPI plan is small (1,000 tokens), so keep it short.', fields: [{ k: 'prompt', label: 'Message', type: 'textarea', ph: 'Ask anything' }, T('system', 'System prompt (optional)'), { k: 'max_tokens', label: 'Max tokens', type: 'number', def: 200 }], submit: 'Send',
    run: async v => { const fd = new FormData(); fd.append('prompt', v.prompt || ''); if (v.system) fd.append('system', v.system); if (v.max_tokens) fd.append('max_tokens', String(v.max_tokens)); return { kind: 'text', data: await api('/v1/deepseek/chat', { method: 'POST', form: fd }) }; } },
  { g: 'DeepSeek', id: 'ds-status', name: 'DeepSeek status', desc: 'Key pool and quota. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/deepseek/status') },
  /* ---- Ladybug AI: built in Zimbabwe by Ntandomods (owner only) ---- */
  { g: 'Ladybug AI', id: 'lbai-chat', name: 'Ask Ladybug AI (owner only)', desc: 'Chat with Ladybug AI. Pick ladybug-ai, ladybug-ai-fast, ladybug-ai-pro, ladybug-ai-vision or ladybug-ai-code.', fields: [{ k: 'message', label: 'Message', type: 'textarea', ph: 'Ask anything' }, S('model', 'Model', [['ladybug-ai', 'Ladybug AI (balanced)'], ['ladybug-ai-fast', 'Fast'], ['ladybug-ai-pro', 'Pro (reasoning)'], ['ladybug-ai-code', 'Code'], ['ladybug-ai-vision', 'Vision']]), T('system', 'Extra instructions (optional)'), { k: 'max_tokens', label: 'Max tokens', type: 'number', def: 800 }], submit: 'Send',
    run: async v => { const j = { message: v.message || '', model: v.model || 'ladybug-ai' }; if (v.system) j.system = v.system; if (v.max_tokens) j.max_tokens = +v.max_tokens; const d = await api('/v1/ladybug-ai/ask', { method: 'POST', json: j }); return { kind: 'text', data: { text: d.reply } }; } },
  { g: 'Ladybug AI', id: 'lbai-translate', name: 'Translate (owner only)', desc: 'Translate text into any language, keeping the tone.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, T('to', 'Translate to', { def: 'Shona' })], submit: 'Translate',
    run: async v => { const d = await api('/v1/ladybug-ai/translate', { method: 'POST', json: { text: v.text || '', to: v.to || 'English' } }); return { kind: 'text', data: { text: d.text } }; } },
  { g: 'Ladybug AI', id: 'lbai-summarize', name: 'Summarize (owner only)', desc: 'Short, bullets or detailed summary of any text.', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, S('style', 'Style', [['short', 'Short'], ['bullets', 'Bullets'], ['detailed', 'Detailed']]), T('language', 'Language (optional)')], submit: 'Summarize',
    run: async v => { const j = { text: v.text || '', style: v.style || 'short' }; if (v.language) j.language = v.language; const d = await api('/v1/ladybug-ai/summarize', { method: 'POST', json: j }); return { kind: 'text', data: { text: d.summary } }; } },
  { g: 'Ladybug AI', id: 'lbai-code', name: 'Code helper (owner only)', desc: 'Write, fix or explain code.', fields: [{ k: 'task', label: 'What do you need?', type: 'textarea', ph: 'Write a Python function that...' }, T('language', 'Language (optional)'), { k: 'code', label: 'Existing code (optional)', type: 'textarea' }], submit: 'Ask',
    run: async v => { const j = { task: v.task || '' }; if (v.language) j.language = v.language; if (v.code) j.code = v.code; const d = await api('/v1/ladybug-ai/code', { method: 'POST', json: j }); return { kind: 'text', data: { text: d.answer } }; } },
  { g: 'Ladybug AI', id: 'lbai-image', name: 'Ladybug AI image (owner only)', desc: 'Text to image.', fields: [{ k: 'prompt', label: 'Prompt', type: 'textarea', ph: 'A red ladybug on a leaf' }], submit: 'Generate',
    run: async v => { const fd = new FormData(); fd.append('prompt', v.prompt || ''); const r = await api('/v1/ladybug-ai/image', { method: 'POST', form: fd, blob: true }); return { kind: 'image', data: { blob: r.blob, name: 'ladybug-ai.png' } }; } },
  { g: 'Ladybug AI', id: 'lbai-speech', name: 'Ladybug AI voice (owner only)', desc: 'Turn text into speech (MP3).', fields: [{ k: 'text', label: 'Text', type: 'textarea' }, T('voice', 'Voice', { def: 'af_heart' })], submit: 'Speak',
    run: async v => { const fd = new FormData(); fd.append('text', v.text || ''); if (v.voice) fd.append('voice', v.voice); const r = await api('/v1/ladybug-ai/speech', { method: 'POST', form: fd, blob: true }); return { kind: 'audio', data: { blob: r.blob, name: 'ladybug-ai.mp3' } }; } },
  { g: 'Ladybug AI', id: 'lbai-info', name: 'About Ladybug AI', desc: 'Who made it, which models it has and whether it is live.', fields: [], submit: 'Show', run: get('/v1/ladybug-ai/info') },
  { g: 'Ladybug AI', id: 'lbai-status', name: 'Ladybug AI status', desc: 'Key pool state. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/ladybug-ai/status') },

  /* ---- Resold RapidAPI services (owner only) ---- */
  { g: 'Owner only', id: 'shazam-url', name: 'Identify a song (audio or video link)', desc: 'What song is playing? Paste a public link to a short audio or video file (mp3, m4a, wav, ogg, mp4, mov, webm). Videos are cut to a short clip first.', fields: [T('url', 'Audio or video link', { ph: 'https://\u2026/clip.mp4' }), { k: 'start', label: 'Listen from (seconds)', type: 'number', def: 0 }, { k: 'retries', label: 'Retries when Shazam is unsure', type: 'number', def: 1 }], submit: 'Identify', run: get('/v1/shazam/recognize') },
  { g: 'Owner only', id: 'shazam-file', name: 'Identify a song (audio or video upload)', desc: 'Upload a short audio clip or a short video and get the title, artist, album, cover and Apple Music link. Video sound is extracted automatically.', fields: [{ k: 'file', label: 'Audio or video file', type: 'file' }, { k: 'start', label: 'Listen from (seconds)', type: 'number', def: 0 }, { k: 'retries', label: 'Retries when Shazam is unsure', type: 'number', def: 1 }], submit: 'Identify',
    run: async v => { const fd = new FormData(); if (v.file) fd.append('file', v.file); fd.append('start', String(v.start || 0)); fd.append('retries', String(v.retries || 1)); return { kind: 'json', data: await api('/v1/shazam/recognize', { method: 'POST', form: fd }) }; } },
  { g: 'Owner only', id: 'shazam-status', name: 'Shazam status', desc: 'Key pool and RapidAPI quota for song recognition. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/shazam/status') },
  { g: 'Owner only', id: 'yts-links', name: 'YTStream direct links', desc: 'Audio and video CDN links from YTStream, nothing stored on this server.', fields: [URL_F()], submit: 'Get links', run: get('/v1/ytstream/links') },
  { g: 'Owner only', id: 'mp36-links', name: 'MP3 link (YouTube MP3)', desc: 'A finished MP3 link from YouTube MP3. Trim it with cut + start/end to spend less quota.', fields: [URL_F(),
      S('cut', 'Trim the MP3', [['false', 'No, whole song'], ['true', 'Yes, cut a section']]),
      T('start', 'Cut from (HH:MM:SS)', { ph: '00:00:30', show: v => v.cut === 'true' }), T('end', 'Cut to (HH:MM:SS)', { ph: '00:00:45', show: v => v.cut === 'true' })],
    submit: 'Get MP3 link', run: get('/v1/mp36/links') },
  { g: 'Owner only', id: 'mp36-status', name: 'YouTube MP3 status', desc: 'Key pool and RapidAPI quota for the YouTube MP3 service. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/mp36/status') },
  { g: 'Owner only', id: 'yts-status', name: 'YTStream status', desc: 'Key pool and quota for YTStream. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/ytstream/status') },
  /* ---- AI Content Detector (owner only) ---- */
  { g: 'AI detector', id: 'aid-text', name: 'AI content detector (owner only)', desc: 'Paste a text and see how much of it reads as written by ChatGPT, GPT-4 or Gemini. Longer text (a few paragraphs) scores more accurately.', fields: [{ k: 'text', label: 'Text to check', type: 'textarea', ph: 'Paste at least a few sentences' }], submit: 'Check text',
    run: async v => ({ kind: 'aidetect', data: await api('/v1/aidetect/text', { method: 'POST', json: { text: v.text || '' } }) }) },
  { g: 'AI detector', id: 'aid-status', name: 'AI detector status', desc: 'Key pool and quota for the detector. Never shows a key.', fields: [], submit: 'Check', run: get('/v1/aidetect/status') },
];

/* keep each group together in the sidebar, in order of first appearance */
(() => { const order = [...new Set(TOOLS.map(t => t.g))]; TOOLS.sort((a, b) => order.indexOf(a.g) - order.indexOf(b.g)); })();

/* ---------- ui ---------- */
let current;
const COLLAPSED = new Set((() => { try { const v = localStorage.getItem('lb_collapsed'); return v === null ? TOOLS.map(t => t.g) : JSON.parse(v); } catch { return []; } })());
let NAVQ = '';
function buildNav() {
  const nav = $('#nav');
  nav.replaceChildren();
  const input = el('input', { id: 'navq', type: 'search', placeholder: `Search ${TOOLS.length} tools…`, 'aria-label': 'Search tools', autocomplete: 'off', spellcheck: 'false' });
  input.value = NAVQ;
  input.addEventListener('input', () => { NAVQ = input.value.trim().toLowerCase(); renderList(); });
  input.addEventListener('keydown', e => { if (e.key === 'Escape') { input.value = ''; NAVQ = ''; renderList(); } });
  const list = el('div', { class: 'navlist' });
  nav.append(el('div', { class: 'navsearch' }, input, el('span', { class: 'kbd' }, '/')), list);

  function renderList() {
    list.replaceChildren();
    let g = null, group = null, shown = 0;
    TOOLS.forEach(t => {
      const hay = (t.name + ' ' + t.g + ' ' + (t.desc || '')).toLowerCase();
      if (NAVQ && !hay.includes(NAVQ)) return;
      if (t.g !== g) {
        g = t.g;
        const gname = t.g;  // capture per group: `g` mutates on the next iteration
        const collapsed = !NAVQ && COLLAPSED.has(gname);
        const count = TOOLS.filter(x => x.g === gname).length;
        group = el('div', { class: 'navgroup' + (collapsed ? ' collapsed' : '') });
        group.append(el('button', {
          class: 'navgrouphead', type: 'button', 'aria-expanded': String(!collapsed),
          onclick: () => {
            if (COLLAPSED.has(gname)) COLLAPSED.delete(gname); else COLLAPSED.add(gname);
            try { localStorage.setItem('lb_collapsed', JSON.stringify([...COLLAPSED])); } catch {}
            renderList();
          },
        }, el('span', { class: 'chev' }, '▶'), el('span', {}, gname), el('span', { class: 'count' }, String(count))));
        list.append(group);
      }
      const b = el('button', { class: 'navitem', 'data-id': t.id, onclick: () => { open(t.id); closeNav(); } }, t.name);
      if (current && t.id === current.id) b.setAttribute('aria-current', 'true');
      group.append(b);
      shown++;
    });
    if (!shown) list.append(el('div', { class: 'empty', style: 'padding:12px 10px' }, `No tools match “${NAVQ}”.`));
  }
  renderList();
  nav._render = renderList;
}


/* thin line icons for the group tiles on the home page (24px grid, 1.5 stroke) */
const ICON_PATHS = {
  Media: '<circle cx="12" cy="12" r="9"/><path d="m10 8.5 5 3.5-5 3.5z"/>',
  YouTube: '<rect x="3" y="5.5" width="18" height="13" rx="3.5"/><path d="m10.5 9.5 4 2.5-4 2.5z"/>',
  'YouTube Scraper API': '<rect x="3" y="5.5" width="18" height="13" rx="3.5"/><path d="M8 12h8M13 9l3 3-3 3"/>',
  'YT-API': '<rect x="3" y="5.5" width="18" height="13" rx="3.5"/><path d="M7.5 9.5 10 12l-2.5 2.5M12.5 14.5h4"/>',
  'Free media': '<path d="M12 3v12m0 0-4-4m4 4 4-4M4 19h16"/>',
  Images: '<rect x="3.5" y="4.5" width="17" height="15" rx="3"/><circle cx="9" cy="10" r="1.6"/><path d="m4 17 5-4.5 3.5 3L16 12l4 4"/>',
  AI: '<path d="M12 3.5 13.9 9l5.6 1.9-5.6 1.9L12 18.5l-1.9-5.7L4.5 10.9 10.1 9z"/><path d="M19 3.5v3M17.5 5h3"/>',
  'Text to anything': '<rect x="4" y="3.5" width="16" height="17" rx="2.5"/><path d="M8 8h3v3H8zM14 8h2M14 11h2M8 15h8"/>',
  RoboMatic: '<rect x="5" y="8" width="14" height="10.5" rx="3"/><path d="M12 4.5V8M9 12.5v1M15 12.5v1M9.5 16h5"/><circle cx="12" cy="4" r="1"/>',
  SoundCloud: '<path d="M7 18.5h9.5a3.5 3.5 0 0 0 .6-6.95A5 5 0 0 0 7.6 10.3 4 4 0 0 0 7 18.5z"/>',
  'Stem splitter': '<path d="M4 9v6M8 6v12M12 10v4M16 5v14M20 9v6"/>',
  'Apple Music': '<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
  'Ladybug AI': '<path d="M12 3.5 13.9 9l5.6 1.9-5.6 1.9L12 18.5l-1.9-5.7L4.5 10.9 10.1 9z"/>',
  Anime: '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 10.5h.01M15.5 10.5h.01M8.8 14.5c1.9 2 4.5 2 6.4 0"/>',
  Business: '<rect x="3.5" y="7.5" width="17" height="12" rx="2.5"/><path d="M9 7.5v-2a1.5 1.5 0 0 1 1.5-1.5h3A1.5 1.5 0 0 1 15 5.5v2M3.5 12.5h17"/>',
  Scrape: '<path d="M8 8 4 12l4 4M16 8l4 4-4 4M13.5 6l-3 12"/>',
  SEO: '<path d="M3.5 17.5 9 12l3.5 3.5L20.5 7M15 7h5.5v5.5"/>',
  Files: '<path d="M6 3.5h8l4 4v13H6z"/><path d="M14 3.5v4h4"/>',
  Music: '<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
  'Music info': '<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
  Utilities: '<path d="M14.5 6.5a4 4 0 0 0-5 5L4 17l3 3 5.5-5.5a4 4 0 0 0 5-5L15.5 12 12 8.5z"/>',
  'Dev tools': '<path d="m8.5 8-4 4 4 4M15.5 8l4 4-4 4"/>',
  'Web check': '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.3 3.7 5.1 3.7 8.5s-1.2 6.2-3.7 8.5c-2.5-2.3-3.7-5.1-3.7-8.5S9.5 5.8 12 3.5z"/>',
  Jobs: '<rect x="3.5" y="7.5" width="17" height="12" rx="2.5"/><path d="M9 7.5v-2h6v2"/>',
  Info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.8h.01"/>',
  More: '<circle cx="6" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="18" cy="12" r="1.2"/>',
  Cards: '<rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="M3.5 10h17"/>',
  Account: '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 19.5c1-3.5 3.8-5 7-5s6 1.5 7 5"/>',
};
const DEFAULT_ICON = '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>';
const groupIcon = g => `<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON_PATHS[g] || DEFAULT_ICON}</svg>`;
const MARK = (px, cls = 'mark') => `<svg class="${cls}" width="${px}" height="${px}" aria-hidden="true"><use href="#lb-mark"/></svg>`;
const GROUP_INFO = {
  Media: 'Download audio or video from YouTube, TikTok, Instagram and more', AI: 'Chat, summaries, copy, translation, images and speech',
  Business: 'VAT, pricing, loans, barcodes, invoices and shop maths', Anime: 'Search, discover, cast, schedules, images and reactions',
  Images: 'Edit, convert and pull colours from any image', Scrape: 'Pull text, products and data out of web pages', SEO: 'Audit a page and hunt broken links',
  Files: 'Store, list and fetch your files', Music: 'Free, licensed music to search and download', Utilities: 'Email checks, DNS, currency and hashes',
  'Dev tools': 'Encoders, formatters, regex, JWT, diffs and more', 'Web check': 'Status, headers, robots.txt and SSL for any site',
  Jobs: 'Search remote job boards and read the market', Info: 'Weather, holidays, crypto, wiki, books and local time',
  More: 'Lyrics, screenshots, cutouts, cards and fun', Cards: 'Welcome and goodbye cards for your community', Account: 'Your usage and downloader health',
  'Free media': 'NASA, Wikimedia Commons, Internet Archive, Pexels and Pixabay — keyless and licensed',
  YouTube: 'Search, inspect and download — self-hosted, no VDA key needed',
  'YouTube Scraper API': 'Search, videos, transcripts, channels, playlists and comments as JSON',
  'YT-API': 'Search, videos, Shorts, channels, playlists, comments, transcripts, subtitles, trending and hashtags',
  Bible: 'NIV verses, chapters and random verse', Genius: 'Lyrics, songs, artists, albums and charts (owner only)', 'ChatGPT-42': 'Chat, images, speech, transcription and humanize (owner only)',
  'Study Bible': 'KJV passages, search, Strong’s lexicon, places and the daily passage (owner only)',
  Movies: 'Where to watch, search, discover, top 10 and new arrivals on every streaming service (owner only)', IMDb: 'Search, ratings, cast, reviews, charts and news from IMDb (owner only)', DeepSeek: 'DeepSeek V3 chat (owner only)', 'Ladybug AI': 'Chat, translate, summarize, code, images and voice. Built in Zimbabwe by Ntandomods (owner only)',
  'Owner only': 'Shazam song recognition, YTStream and YouTube MP3 (owner key required)',
  'Text to anything': 'QR codes, barcodes, HTML to PDF and reading text from images',
  RoboMatic: 'Chat with a RoboMatic.AI bot, with sessions that remember the conversation',
  SoundCloud: 'Search tracks, playlists, albums and artists, and browse profiles and trending',
  'Stem splitter': 'Upload a song and get vocals, drums, bass and the rest as separate tracks',
  'Apple Music': 'Track download details and batches (owner only)',
  'AI detector': 'How much of a text reads as ChatGPT, GPT-4 or Gemini (owner only)',
  'Music info': 'Deezer + iTunes metadata, covers and 30-second previews',
};
const FEATURED = new Set(['Text to anything', 'SoundCloud', 'Stem splitter', 'RoboMatic', 'Media', 'YouTube', 'YouTube Scraper API', 'YT-API', 'Free media', 'AI', 'Music info', 'Business', 'Anime']);
/* Plain-language starting points for new users: [tool id, title, one-line promise] */
const TASKS = [
  ['dl', 'Save a video or song', 'Paste a YouTube, TikTok or Instagram link and get an MP3 or MP4.'],
  ['yt-search', 'Search YouTube', 'Find videos by name and see their details.'],
  ['free-search', 'Find free photos and videos', 'Licensed images, video and audio you can use.'],
  ['x-rmbg', 'Remove a photo background', 'Paste an image link, get a transparent PNG.'],
  ['qr', 'Make a QR code', 'Turn any link or text into a QR code.'],
  ['desc', 'Write a product description', 'Let AI draft the text for your product.'],
  ['chat', 'Ask AI anything', 'Type a question or request and get an answer.'],
  ['b-inv', 'Create an invoice', 'Totals, tax and due date in one printable page.'],
  ['mi-search', 'Look up a song or artist', 'Cover art, release date and a 30-second preview.'],
  ['i-weather', 'Check the weather', 'Current weather and forecast for any city.'],
];

/* One-click free key (50 test requests). One key per user: the server remembers the browser and IP. */
function lbFingerprint() {
  try {
    let fp = localStorage.getItem('lb_fp');
    if (!fp) { fp = Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.setItem('lb_fp', fp); }
    return fp;
  } catch { return ''; }
}
async function freeKeyStatus() {
  try {
    const r = await fetch('/v1/pricing/free-key/status', { headers: { 'X-LB-FP': lbFingerprint() } });
    return r.ok ? await r.json() : { claimed: false };
  } catch { return { claimed: false }; }
}
async function getFreeKey(btn) {
  const label = btn && btn.textContent;
  if (btn) { btn.disabled = true; btn.textContent = 'Creating your key…'; }
  let data = {}, ok = false, detail = '';
  try {
    const r = await fetch('/v1/pricing/free-key', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-LB-FP': lbFingerprint() }, body: JSON.stringify({ fingerprint: lbFingerprint() }) });
    data = await r.json().catch(() => ({}));
    ok = r.ok; detail = data.detail || '';
  } catch { /* handled below */ }
  if (btn) { btn.disabled = false; btn.textContent = label; }
  if (!ok || !data.key) {
    if (detail && /already/i.test(detail)) toast('You already claimed your one free test key. See plans for more requests.', 'bad');
    else toast('Could not create a free key right now. Wait a few seconds and try again.', 'bad');
    return;
  }
  localStorage.setItem('ladybug_key', data.key);
  $('#apikey').value = data.key;
  try { await navigator.clipboard.writeText(data.key); } catch { /* clipboard is optional */ }
  toast(data.reused ? 'You already have your free key — loaded and copied it for you.' : 'Free key created and saved. You have 50 free requests. One free key per user.', 'ok');
  keyChanged();
  if (location.hash === '#key') keyDashboard();
}
/* Refresh the free-key button so a claimed user is told up front instead of getting an error. */
async function refreshFreeKeyButton() {
  const fb = $('#freekeybtn'); if (!fb || getKey()) return;
  const st = await freeKeyStatus();
  if (st.claimed) { fb.textContent = 'Free key claimed'; fb.title = 'Only one free test key is allowed per user'; }
}
/* Everything that depends on "do we have a key?" listens here. */
function keyChanged() {
  checkKey(); refreshUsage();
  document.querySelectorAll('[data-needs-key]').forEach(n => { n.hidden = !!getKey(); });
  document.querySelectorAll('[data-has-key]').forEach(n => { n.hidden = !getKey(); });
  const fb = $('#freekeybtn'); if (fb) fb.hidden = !!getKey();
}
/* Turn raw errors into something a first-time user can act on. */
function friendlyError(err) {
  const st = err && err.status, m = (err && err.message) || '';
  if (st === 401 || st === 403) return { t: 'Your key is missing or not working', m: 'Get a free key in one click, or paste your own key in the box at the top and press Save.', key: true };
  if (st === 429 || /quota|limit/i.test(m) && st >= 400) return { t: 'You have used all your requests for now', m: 'Free keys include 50 requests. See the plans to keep going.', plans: true };
  if (st >= 500) return { t: 'The server had a problem', m: 'This is not your fault. Wait a moment and press the button again. ' + (m ? 'Details: ' + m : '') };
  if (!st) return { t: 'Could not reach the server', m: 'Check your internet connection and try again.' };
  return { t: 'That did not work', m: m || 'Check the boxes above and try again.' };
}
function friendlyErrBox(err) {
  const f = friendlyError(err);
  return el('div', { class: 'card err' }, el('b', {}, f.t), f.m,
    f.key ? el('div', { class: 'erract' }, el('button', { class: 'go sm', type: 'button', onclick: e => getFreeKey(e.target) }, 'Get a free key')) : '',
    f.plans ? el('div', { class: 'erract' }, el('a', { class: 'go sm', href: '/pricing' }, 'See plans')) : '');
}
/* A small banner shown only while there is no key. */
const keyBanner = () => {
  const b = el('div', { class: 'keybanner', 'data-needs-key': '' },
    el('span', {}, el('b', {}, tr('step1_t') + ' '), tr('step1_d')),
    el('button', { type: 'button', class: 'go sm', onclick: e => getFreeKey(e.target) }, tr('step1_btn')));
  b.hidden = !!getKey();
  return b;
};
function stepsBlock() {
  const has = !!getKey();
  const step = (n, title, text, extra) => el('li', { class: 'step' }, el('span', { class: 'sn' }, n), el('div', {}, el('b', {}, title), el('p', {}, text), extra || ''));
  return el('ol', { class: 'steps', 'aria-label': 'How it works' },
    step('1', has ? tr('step1_saved_t') : tr('step1_t'), has ? tr('step1_saved_d') : tr('step1_d'),
      has ? el('a', { class: 'steplink', href: '/pricing' }, tr('step1_link'))
          : el('button', { class: 'go sm', type: 'button', 'data-needs-key': '', onclick: e => getFreeKey(e.target).then(home) }, tr('step1_btn'))),
    step('2', tr('step2_t'), tr('step2_d')),
    step('3', tr('step3_t'), tr('step3_d')));
}
const TOUR_SCENES = [
  { k: '01 · MEDIA', t: 'Every idea starts with a question.', s: 'YouTube audio and video, music, shorts, playlists and transcripts — send a link and Ladybug finds the media.', chips: ['ytmp3', 'ytmp4', 'playlist', 'transcript', 'music'] },
  { k: '02 · AI', t: 'Need AI? Just ask.', s: 'Chat with models, generate images, turn text into speech, or summarize a whole page in one call.', chips: ['ai/ask', 'ai/image', 'ai/tts', 'summarize'] },
  { k: '03 · BUSINESS', t: 'Built for real work.', s: 'Validate emails, check links, build invoices, or look up company data with clean JSON back every time.', chips: ['email-validate', 'links-check', 'invoice', 'company'] },
  { k: '04 · DEVELOPERS', t: 'One key. 390+ endpoints.', s: 'Scrape pages, extract products, resize and convert images, generate QR codes, check DNS — no scraping headaches.', chips: ['scrape/page', 'image/resize', 'qr', 'dns'] },
  { k: '05 · START FREE', t: 'Start building today.', s: 'Get a free key, test it in seconds, and scale when you are ready. Visit lbapi.ntando.bbroot.com.', chips: ['50 free requests', 'one API key', 'clean JSON'] },
  { k: '06 · WITH LOVE', t: 'Built with love. Powered by Ntandomods.', s: 'I love Ntandomods. Ladybug APIs — where every request feels like a love letter.', chips: ['built with love', 'I love Ntandomods', 'Ntandomods'] },
];
function openTour() {
  if ($('#cinTour')) return;
  let i = 0, timer = null, raf = null, ended = false, muted = false;
  const A = window.LB_TOUR_AUDIO || null;
  const scene = el('div', { class: 'cin-scene' });
  const dots = el('div', { class: 'cin-dots' });
  const bar = el('i', { class: 'cin-prog' });
  const clock = el('span', { class: 'cin-clock' }, '0:00 / 2:00');
  const btnPlay = el('button', { class: 'nav cin-pp', type: 'button', 'aria-label': 'Pause tour', title: 'Pause / play' }, '❚❚');
  const btnMute = el('button', { class: 'nav cin-mm', type: 'button', 'aria-label': 'Mute sound', title: 'Mute / unmute sound' }, '🔊');
  const music = A && A.music ? new Audio(A.music) : null;
  if (music) { music.loop = true; music.volume = 0.22; music.preload = 'auto'; }
  let voice = A && A.s1 ? new Audio() : null;
  if (voice) { voice.preload = 'auto'; }
  const fmt = s => { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
  const DUR = [28.4, 14.7, 12.2, 23.1, 27.6, 13.9];
  const VOICE_TOTAL = DUR.reduce((a, b) => a + b, 0);
  const totalEstimate = 120;
  let holdStart = 0, holdRaf = null;

  const stopRaf = () => { if (raf) { cancelAnimationFrame(raf); raf = null; } if (holdRaf) { cancelAnimationFrame(holdRaf); holdRaf = null; } if (music) music.volume = muted ? 0 : 0.22; };
  const sceneBase = n => DUR.slice(0, n).reduce((a, b) => a + b, 0);
  const tickProgress = () => {
    if (!voice) return;
    const base = sceneBase(i);
    const dur = DUR[i] || 20;
    const t = Math.min(voice.currentTime || 0, dur);
    const elapsed = base + t;
    bar.style.width = Math.min(100, (elapsed / VOICE_TOTAL) * 100) + '%';
    clock.textContent = fmt(elapsed) + ' / 2:00';
    if (!voice.paused && !voice.ended) raf = requestAnimationFrame(tickProgress);
  };

  const paint = () => {
    const sc = TOUR_SCENES[i];
    scene.className = 'cin-scene';
    scene.replaceChildren(
      el('span', { class: 'k' }, sc.k),
      el('h3', {}, sc.t),
      el('p', {}, sc.s),
      el('div', { class: 'cin-chips' }, sc.chips.map(c => el('code', {}, c))));
    void scene.offsetWidth; scene.classList.add('in');
    dots.replaceChildren(...TOUR_SCENES.map((_, n) => el('b', { class: n === i ? 'on' : '' })));
    ended = false; btnPlay.textContent = '❚❚';
    stopRaf(); bar.style.animation = 'none'; bar.style.width = '0%';
    if (voice) {
      try { voice.pause(); } catch (e) {}
      voice.onended = null;
      voice.src = A['s' + (i + 1)] || '';
      voice.currentTime = 0;
      voice.onended = () => { if (i < TOUR_SCENES.length - 1) go(i + 1); else holdEnd(); };
      const p = voice.play();
      if (p && p.catch) p.catch(() => { fallbackTimer(); });
      raf = requestAnimationFrame(tickProgress);
    } else {
      fallbackTimer();
    }
  };
  const holdEnd = () => {
    // Hold the final frame while the music fades out, so the tour lands on 2:00.
    stopRaf(); bar.style.width = '100%';
    holdStart = performance.now();
    const step = () => {
      const t = VOICE_TOTAL + (performance.now() - holdStart) / 1000;
      clock.textContent = fmt(Math.min(t, totalEstimate)) + ' / 2:00';
      if (t < totalEstimate && !muted && music) { music.volume = Math.max(0.06, 0.22 * (1 - (t - VOICE_TOTAL) / (totalEstimate - VOICE_TOTAL))); }
      if (t < totalEstimate) holdRaf = requestAnimationFrame(step); else finish();
    };
    holdRaf = requestAnimationFrame(step);
  };
  const fallbackTimer = () => {
    clearTimeout(timer);
    timer = setTimeout(() => { if (i < TOUR_SCENES.length - 1) go(i + 1); else holdEnd(); }, 7000);
    bar.style.animation = 'cin-progress 7s linear forwards';
  };
  const finish = () => {
    ended = true; btnPlay.textContent = '↻'; stopRaf();
    bar.style.width = '100%';
    clock.textContent = '2:00 / 2:00';
    if (music) { try { music.pause(); } catch (e) {} }
  };
  const go = n => { clearTimeout(timer); i = (n + TOUR_SCENES.length) % TOUR_SCENES.length; paint(); if (voice && music && music.paused && !muted) music.play().catch(() => {}); };
  const togglePlay = () => {
    if (!voice) return;
    if (ended) { go(0); if (music) music.play().catch(() => {}); return; }
    if (voice.paused) { voice.play().catch(() => {}); btnPlay.textContent = '❚❚'; raf = requestAnimationFrame(tickProgress); if (music && !muted) music.play().catch(() => {}); }
    else { voice.pause(); btnPlay.textContent = '▶'; stopRaf(); if (music) music.pause(); }
  };
  const toggleMute = () => {
    muted = !muted;
    if (voice) voice.muted = muted;
    if (music) music.muted = muted;
    btnMute.textContent = muted ? '🔇' : '🔊';
    btnMute.setAttribute('aria-label', muted ? 'Unmute sound' : 'Mute sound');
  };
  const close = () => {
    clearTimeout(timer); stopRaf();
    try { if (voice) voice.pause(); if (music) music.pause(); } catch (e) {}
    m.remove(); document.removeEventListener('keydown', onKey);
  };
  const onKey = e => {
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowRight') go(i + 1);
    else if (e.key === 'ArrowLeft') go(i - 1);
    else if (e.key === ' ') { e.preventDefault(); togglePlay(); }
  };
  const m = el('div', { class: 'cin-modal', id: 'cinTour', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Ladybug API tour', onclick: e => { if (e.target === m) close(); } },
    el('div', { class: 'frame cin-player' },
      el('button', { class: 'x', type: 'button', 'aria-label': 'Close tour', onclick: close }, '✕'),
      el('div', { class: 'cin-stage' },
        el('div', { class: 'cin-orb' }),
        el('span', { class: 'cin-mark', html: '<svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="tgS" x1="18%" y1="8%" x2="82%" y2="96%"><stop offset="0" stop-color="#FF8A6B"/><stop offset=".5" stop-color="#F23B2A"/><stop offset="1" stop-color="#A81F16"/></linearGradient></defs><path d="M24.2 14.4C21.6 8.6 17.4 6.4 12.4 7.4M39.8 14.4C42.4 8.6 46.6 6.4 51.6 7.4" fill="none" stroke="#F4EDE2" stroke-width="2.8" stroke-linecap="round"/><circle cx="12" cy="7.6" r="2.3" fill="#F4EDE2"/><circle cx="52" cy="7.6" r="2.3" fill="#F4EDE2"/><path d="M32 17C20 17 9.5 26 9.5 38.6 9.5 51 19.6 60 32 60S54.5 51 54.5 38.6C54.5 26 44 17 32 17Z" fill="url(#tgS)"/><path d="M32 19V62" stroke="#14100D" stroke-width="3" stroke-linecap="round"/><g fill="#14100D"><circle cx="20.6" cy="36" r="5"/><circle cx="23" cy="50" r="3.6"/><circle cx="43.4" cy="35" r="4.2"/><circle cx="41.2" cy="49.4" r="4.4"/></g><path d="M17.4 25.4C17.4 15.6 24 11 32 11s14.6 4.6 14.6 14.4C42.6 23 37.6 22 32 22S21.6 23 17.4 25.4Z" fill="#F4EDE2"/><circle cx="25.8" cy="17.2" r="2" fill="#14100D"/><circle cx="38.2" cy="17.2" r="2" fill="#14100D"/></svg>' }),
        scene,
        el('div', { class: 'cin-progress' }, bar)),
      el('div', { class: 'bar' },
        el('button', { class: 'nav', type: 'button', 'aria-label': 'Previous scene', onclick: () => go(i - 1) }, '‹'),
        btnPlay,
        el('b', {}, 'Ladybug API — the 2-minute tour'),
        clock,
        dots,
        btnMute,
        el('button', { class: 'nav', type: 'button', 'aria-label': 'Next scene', onclick: () => go(i + 1) }, '›'))));
  btnPlay.addEventListener('click', togglePlay);
  btnMute.addEventListener('click', toggleMute);
  document.addEventListener('keydown', onKey);
  document.body.append(m);
  if (music) music.play().catch(() => {});
  paint();
}

function whyBlock() {
  const items = [
    ['⚡', tr('why1_t'), tr('why1_d')],
    ['🧩', tr('why2_t'), tr('why2_d')],
    ['🛡️', tr('why3_t'), tr('why3_d')],
    ['💸', tr('why4_t'), tr('why4_d')],
    ['🔌', tr('why5_t'), tr('why5_d')],
    ['📊', tr('why6_t'), tr('why6_d')],
  ];
  return el('section', { class: 'cin-section why-section', 'aria-label': tr('why_h2') },
    el('div', { class: 'cin-sec-head' },
      el('span', { class: 'kicker' }, tr('why_kicker')),
      el('h2', {}, tr('why_h2')),
      el('p', {}, tr('why_p'))),
    el('div', { class: 'why-grid' }, items.map(([ic, ti, d]) =>
      el('article', { class: 'why-card' }, el('span', { class: 'why-ic' }, ic), el('h3', {}, ti), el('p', {}, d)))));
}

function animeBlock() {
  const anime = TOOLS.filter(t2 => /anime/i.test(t2.g) || /anime|waifu|neko|konachan|manga|otaku/i.test(t2.name + ' ' + (t2.desc || ''))).slice(0, 8);
  const list = anime.length ? anime : TOOLS.filter(t2 => t2.g === 'Anime').slice(0, 8);
  return el('section', { class: 'cin-section anime-section', 'aria-label': 'Anime tools' },
    el('div', { class: 'cin-sec-head' },
      el('span', { class: 'kicker' }, tr('anime_kicker')),
      el('h2', {}, tr('anime_h2')),
      el('p', {}, tr('anime_p'))),
    el('div', { class: 'anime-grid' }, (list.length ? list : [{ id: 'anime', name: 'Anime', desc: 'Anime tools on Ladybug API' }]).map(tl =>
      el('button', { class: 'anime-card', type: 'button', onclick: () => { if (tl.id) open(tl.id); } },
        el('span', { class: 'anime-art', 'aria-hidden': 'true' }, '🐞'),
        el('b', {}, tl.name),
        el('span', {}, tl.desc || 'Anime tool'),
        el('i', {}, tr('open'))))),
    el('div', { class: 'anime-credit' },
      el('span', { class: 'anime-credit-mark', html: MARK(18) }),
      el('span', {}, tr('anime_credit') + ' ', el('b', {}, tr('powered_by')))));
}

function home() {
  current = null;
  history.replaceState(null, '', '#home');
  const all = [...new Set(TOOLS.map(t => t.g))];
  const groups = [...all.filter(g => FEATURED.has(g)), ...all.filter(g => !FEATURED.has(g))];
  const input = el('input', { type: 'search', id: 'homeq', placeholder: tr('hero_search'), 'aria-label': 'Find a tool', autocomplete: 'off', spellcheck: 'false' });
  const body = el('div');
  const open1 = id => { open(id); };
  const draw = () => {
    const q = input.value.trim().toLowerCase();
    body.replaceChildren();
    if (q) {
      const hits = TOOLS.filter(t => (t.name + ' ' + t.g + ' ' + (t.desc || '')).toLowerCase().includes(q)).slice(0, 12);
      body.append(hits.length ? el('div', { class: 'results' }, hits.map((t, i) => el('button', { class: 'res' + (i ? '' : ' sel'), type: 'button', onclick: () => open1(t.id) }, el('b', {}, t.name), el('span', {}, t.desc || ''), el('i', {}, t.g))))
        : el('div', { class: 'empty' }, tr('nothing', { q: input.value.trim() })));
      return;
    }
    body.append(el('h2', {}, tr('tasks_h2')), el('div', { class: 'tasks' }, TASKS.filter(([id]) => TOOLS.some(t => t.id === id)).map(([id, title, text]) => {
      const t = TOOLS.find(x => x.id === id);
      return el('button', { class: 'task', type: 'button', onclick: () => open1(id) }, el('span', { class: 'ic', html: groupIcon(t.g) }), el('b', {}, title), el('span', {}, text), el('i', {}, tr('open')));
    })));
    body.append(el('h2', { class: 'h2b' }, tr('browse_h2', { n: TOOLS.length })), el('div', { class: 'tiles' }, groups.map(g => {
      const ts = TOOLS.filter(t => t.g === g);
      return el('button', { class: 'tile' + (FEATURED.has(g) ? ' big' : ''), type: 'button', onclick: () => open1(ts[0].id) },
        el('span', { class: 'ic', html: groupIcon(g) }),
        el('span', { class: 'th' }, el('b', {}, g), el('span', { class: 'n' }, tr('tools_count', { n: ts.length }))),
        el('p', {}, GROUP_INFO[g] || ts.slice(0, 3).map(t => t.name).join(', ')),
        el('span', { class: 'ex' }, ts.slice(0, 3).map(t => t.name).join(' · ')));
    })));
  };
  input.addEventListener('input', draw);
  input.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); const f = body.querySelector('.res'); if (f) f.click(); } });
  const hero = el('div', { class: 'hero' },
    el('div', {}, el('span', { class: 'eyebrow', html: `<b>BETA</b> ${tr('eyebrow')}` }),
      el('h1', { html: `${tr('hero_one_key')} ${TOOLS.length} <em>${tr('hero_tools')}</em>` }),
      el('p', { class: 'lede' }, tr('hero_lede')),
      el('div', { class: 'bigsearch', html: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>' }, input, el('span', { class: 'kbd' }, '/')),
      ),
    el('div', { class: 'herocta' },
      el('a', { class: 'cta', href: '/simple' }, '✨ Simple mode (beta)'),
      el('a', { class: 'cta', href: '/os' }, tr('cta_os')),
      el('button', { class: 'cta watch', type: 'button', onclick: openTour }, el('span', { class: 'play' }, '▶'), tr('cta_tour')),
      el('a', { class: 'cta alt', href: '/pricing' }, tr('cta_pricing')),
      el('a', { class: 'cta alt', href: '/docs', target: '_blank', rel: 'noopener' }, tr('cta_docs'))),
    el('span', { html: MARK(176, 'mark heromark') }));
  const strip = el('button', { class: 'cin-strip', type: 'button', 'aria-label': tr('tour_title'), onclick: openTour },
    el('img', { src: '/ui/brand/promo-poster.svg', alt: '', loading: 'lazy' }),
    el('span', { class: 'copy' },
      el('span', { class: 'kicker' }, tr('strip_kicker')),
      el('span', { class: 'title' }, tr('strip_title')),
      el('span', { class: 'sub' }, tr('strip_sub')),
      el('span', { class: 'playrow' }, el('i', {}, '▶'), tr('strip_play'))));

  $('#tool').replaceChildren(el('div', { class: 'home' }, hero, favBlock(), recentBlock(), strip, stepsBlock(), whyBlock(), body, animeBlock(), el('footer', { class: 'cin-foot' },
    el('span', { class: 'cin-foot-mark', html: MARK(22) }),
    el('b', {}, tr('anime_credit')),
    el('span', {}, tr('powered_by') + ' · Built with love 🤍'),
    el('span', { class: 'cin-foot-links' }, el('a', { href: '/docs', target: '_blank', rel: 'noopener' }, tr('docs')), el('a', { href: '/pricing' }, tr('pricing')), el('a', { href: '/os' }, tr('os')), el('a', { href: '/status', target: '_blank', rel: 'noopener' }, 'Status')))));

  document.querySelectorAll('nav button').forEach(b => b.removeAttribute('aria-current'));
  if ($('#nav')._render) $('#nav')._render();
  draw();
}
async function refreshUsage() {
  const box = $('#usage');
  if (!getKey()) { box.hidden = true; return; }
  try {
    const r = await fetch('/v1/account/usage', { headers: { 'X-API-Key': getKey() } });
    if (!r.ok) { box.hidden = true; return; }
    const u = await r.json();
    box.hidden = false;
    if (!u.enabled || !u.limit) { $('#usagenum').textContent = 'unlimited'; $('#usagebar').style.width = '0'; return; }
    $('#usagenum').textContent = `${u.used.toLocaleString()} / ${u.limit.toLocaleString()} today`;
    $('#usagebar').style.width = Math.min(100, Math.round(u.used / u.limit * 100)) + '%';
    box.classList.toggle('warn', u.used / u.limit > 0.8);
  } catch { box.hidden = true; }
}
async function keyDashboard() {
  current = null;
  history.replaceState(null, '', '#key');
  document.querySelectorAll('nav button').forEach(b => b.removeAttribute('aria-current'));
  if ($('#nav')._render) $('#nav')._render();
  const root = el('div', { class: 'home keydash' });
  const head = el('div', { class: 'toolhead' }, el('a', { class: 'back', href: '#home' }, tr('all_tasks')), el('span', { class: 'crumb' }, tr('account')), el('h1', {}, tr('kd_title')), el('p', {}, tr('kd_sub')));
  root.append(head);
  const body = el('div', {});
  root.append(body);
  $('#tool').replaceChildren(root);
  const key = getKey();
  if (!key) {
    body.append(el('div', { class: 'card kd-empty' },
      el('b', {}, tr('kd_empty_t')),
      el('p', {}, tr('kd_empty_p')),
      el('div', { class: 'erract' }, el('button', { class: 'go sm', type: 'button', onclick: e => getFreeKey(e.target) }, tr('kd_claim')))));
    return;
  }
  body.append(el('div', { class: 'loading' }, el('span', { class: 'crawl', html: MARK(22) }), tr('kd_loading')));
  let d;
  try { d = await api('/v1/account/overview'); }
  catch (e) { body.replaceChildren(friendlyErrBox(e)); return; }
  const u = d.usage || {};
  const pct = u.enabled && u.limit ? Math.min(100, Math.round((u.used || 0) / u.limit * 100)) : 0;
  const tierLabel = { free_test: tr('tier_free'), admin_unlimited: tr('tier_admin'), paid: tr('tier_paid') }[d.tier] || d.tier;
  const resetTxt = u.is_unlimited ? tr('kd_no_limit') : (u.reset_in ? tr('kd_reset_in', { h: Math.floor(u.reset_in / 3600), m: Math.floor((u.reset_in % 3600) / 60) }) : '—');
  const copyKey = el('button', { class: 'sm', type: 'button', onclick: e => { navigator.clipboard.writeText(getKey()); e.target.textContent = tr('kd_copied'); setTimeout(() => e.target.textContent = tr('kd_copy'), 1400); } }, tr('kd_copy'));
  const cardKey = el('div', { class: 'kd-card kd-key' },
    el('div', { class: 'kd-top' }, el('span', { class: 'kd-badge ' + (d.tier === 'admin_unlimited' ? 'admin' : d.tier === 'paid' ? 'paid' : 'free') }, tierLabel), el('span', { class: 'kd-mask mono' }, d.key_masked || '***'), copyKey),
    el('div', { class: 'kd-usage' },
      el('div', { class: 'kd-ring' + (pct > 80 ? ' warn' : ''), style: `--p:${pct}` }, el('b', {}, u.is_unlimited ? '∞' : String(u.remaining ?? '—')), el('span', {}, u.is_unlimited ? tr('kd_unlimited') : tr('kd_left'))),
      el('div', { class: 'kd-meterwrap' },
        el('div', { class: 'kd-meterhead' }, el('b', {}, u.is_unlimited ? tr('kd_unlimited_req') : tr('kd_used_of', { u: (u.used || 0).toLocaleString(), l: (u.limit || 0).toLocaleString() })), el('span', {}, resetTxt)),
        el('div', { class: 'kd-bar' }, el('i', { style: `width:${pct}%` })),
        el('div', { class: 'kd-meta' }, el('span', {}, tr('kd_window')), el('span', {}, tr('kd_limit')), el('span', {}, d.created_at ? tr('kd_created', { d: new Date(d.created_at).toLocaleDateString() }) : '')))),
    d.tier === 'free_test' ? el('div', { class: 'kd-actions' },
      el('button', { class: 'sm', type: 'button', onclick: async e => {
        e.target.disabled = true;
        try {
          const r = await fetch('/v1/account/rotate', { method: 'POST', headers: { 'X-API-Key': getKey(), 'Content-Type': 'application/json', 'X-LB-FP': lbFingerprint() }, body: JSON.stringify({ fingerprint: lbFingerprint() }) });
          const j = await r.json();
          if (!r.ok || !j.key) throw new Error(j.detail || 'Could not rotate the key');
          localStorage.setItem('ladybug_key', j.key); $('#apikey').value = j.key;
          try { await navigator.clipboard.writeText(j.key); } catch {}
          toast('Key rotated and copied. Your old key no longer works.', 'ok'); keyChanged(); keyDashboard();
        } catch (err) { toast(err.message || 'Could not rotate the key', 'bad'); e.target.disabled = false; }
      } }, tr('kd_rotate')),
      el('a', { class: 'sm', href: '/pricing' }, tr('kd_need_more'))) : '');
  // 24h history chart
  const hist = d.history || [];
  const maxH = Math.max(1, ...hist.map(h => h.count));
  const chart = el('div', { class: 'kd-card kd-chart' },
    el('h3', {}, tr('kd_last24')),
    el('div', { class: 'kd-bars' }, hist.map(h => el('i', { title: `${h.count} request${h.count === 1 ? '' : 's'} at ${new Date(h.hour * 1000).getHours()}:00`, style: `height:${Math.max(3, Math.round(h.count / maxH * 100))}%` }))),
    el('div', { class: 'kd-axis' }, el('span', {}, tr('kd_ago')), el('span', {}, tr('kd_now'))));
  // endpoints table
  const eps = d.endpoints || [];
  const epCard = el('div', { class: 'kd-card kd-eps' },
    el('h3', {}, tr('kd_top')),
    eps.length ? el('div', { class: 'kd-eplist' }, eps.map(e => el('div', { class: 'kd-eprow' }, el('code', {}, e.endpoint), el('span', {}, e.count === 1 ? tr('kd_call', { n: e.count }) : tr('kd_calls', { n: e.count })))))
      : el('p', { class: 'kd-muted' }, tr('kd_no_calls')));
  body.replaceChildren(el('div', { class: 'kd-grid' }, cardKey, chart, epCard));
  refreshUsage();
}
function open(id, preset = {}) {
  if (id === 'key') return keyDashboard();
  if (!id || id === 'home' || !TOOLS.some(t => t.id === id)) return home();
  current = TOOLS.find(t => t.id === id);
  rememberTool(id);
  COLLAPSED.delete(current.g);  // always show the group you are working in
  history.replaceState(null, '', '#' + current.id);
  document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-current', b.dataset.id === current.id));
  const vals = {}, wrap = {};
  const form = el('form', { class: 'tool', autocomplete: 'off' });
  const out = el('div', { id: 'out', 'aria-live': 'polite' });
  const refresh = () => current.fields.forEach(f => { if (f.show) wrap[f.k].style.display = f.show(vals) ? '' : 'none'; });
  const grid = el('div', { class: 'row' });
  current.fields.forEach(f => {
    vals[f.k] = preset[f.k] ?? f.def ?? (f.type === 'select' ? f.opts[0][0] : '');
    let inp;
    if (f.type === 'textarea') inp = el('textarea', { id: 'f_' + f.k, placeholder: f.ph || '' });
    else if (f.type === 'select') inp = el('select', { id: 'f_' + f.k }, f.opts.map(([v, l]) => el('option', { value: v }, l)));
    else inp = el('input', { id: 'f_' + f.k, type: f.type === 'number' ? 'number' : f.type === 'file' ? 'file' : 'text', placeholder: f.ph || '' });
    if (f.type !== 'file') inp.value = vals[f.k];
    inp.addEventListener(f.type === 'select' || f.type === 'file' ? 'change' : 'input', () => { vals[f.k] = f.type === 'file' ? inp.files[0] : inp.value; refresh(); });
    wrap[f.k] = el('div', { class: 'field', style: f.type === 'textarea' || f.k === 'url' || f.k === 'data' || f.k === 'prompt' ? 'grid-column:1/-1' : '' }, el('label', { for: 'f_' + f.k }, f.label), inp);
    grid.append(wrap[f.k]);
  });
  const btn = el('button', { class: 'go', type: 'submit' }, current.submit);
  const hasEx = current.fields.some(f => f.ph && f.type !== 'file' && f.type !== 'select' && (vals[f.k] === '' || vals[f.k] == null));
  const exBtn = hasEx ? el('button', { class: 'ghostbtn', type: 'button', title: 'Fill the empty boxes with sample values so you can see how it works', onclick: () => {
    current.fields.forEach(f => { if (f.ph && f.type !== 'file' && f.type !== 'select' && !vals[f.k]) { vals[f.k] = f.ph; $('#f_' + f.k).value = f.ph; } });
    refresh(); toast('Example filled in. Now press the button.');
  } }, 'Try an example') : '';
  form.append(grid, el('div', { class: 'actions' }, btn, exBtn, el('span', { class: 'hint' }, 'Results appear below.')));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (!getKey()) { out.replaceChildren(friendlyErrBox({ status: 401 })); $('#apikey').focus(); return; }
    CALLS = [];
    btn.disabled = true; out.replaceChildren(el('div', { class: 'loading' }, el('span', { class: 'crawl', html: MARK(22) }), 'Working…'));
    try {
      const { kind, data } = await current.run({ ...vals });
      const node = kind === 'files' ? await R.files() : R[kind](data);
      const dev = apiBox(CALLS.find(c => c.path.startsWith('/v1/') && !c.path.includes('/files/')));
      out.replaceChildren(node, dev ? el('details', { class: 'devbox' }, el('summary', {}, 'For developers: show the API request'), dev) : '');
      out.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } catch (err) {
      out.replaceChildren(friendlyErrBox(err));
    }
    btn.disabled = false; refreshUsage();
  });
  refresh();
  $('#tool').replaceChildren(keyBanner(), el('div', { class: 'toolhead' }, el('a', { class: 'back', href: '#home' }, tr('all_tasks')), el('span', { class: 'crumb' }, current.g), el('div', { class: 'toolhead-row' }, el('h1', {}, current.name), starBtn(current.id, 'star big')), el('p', {}, current.desc)), form, out);
  if ($('#nav')._render) $('#nav')._render();
}
const fullKey = u => u + (u.includes('?') ? '&' : '?') + 'apikey=' + encodeURIComponent(getKey());
function snippetFor(lang, c, url) {
  const key = getKey() || 'YOUR_KEY';
  const body = c.json ? JSON.stringify(c.json) : null;
  const cleanUrl = url.replace(/[?&]+$/, '');
  url = cleanUrl;
  const qsUrl = c.method === 'GET' ? cleanUrl + (cleanUrl.includes('?') ? '&' : '?') + 'apikey=' + key : url;
  if (lang === 'curl') {
    return c.method === 'GET'
      ? `curl -H "X-API-Key: ${key}" "${url}"`
      : `curl -X ${c.method} -H "X-API-Key: ${key}" -H "Content-Type: application/json" -d '${body}' "${url}"`;
  }
  if (lang === 'js') {
    const opts = c.method === 'GET'
      ? `{ headers: { 'X-API-Key': '${key}' } }`
      : `{\n  method: '${c.method}',\n  headers: { 'X-API-Key': '${key}', 'Content-Type': 'application/json' },\n  body: JSON.stringify(${body}) }`;
    return `const res = await fetch('${qsUrl}', ${opts});\nconst data = await res.json();\nconsole.log(data);`;
  }
  if (lang === 'python') {
    if (c.method === 'GET') return `import requests\n\nr = requests.get("${qsUrl}", headers={"X-API-Key": "${key}"})\nprint(r.json())`;
    return `import requests\n\nr = requests.${c.method.toLowerCase()}(\n    "${url}",\n    headers={"X-API-Key": "${key}"},\n    json=${body.replace(/true/g, 'True').replace(/false/g, 'False').replace(/null/g, 'None')},\n)\nprint(r.json())`;
  }
  if (lang === 'php') {
    const headers = c.method === 'GET'
      ? `"X-API-Key: ${key}"`
      : `"X-API-Key: ${key}",\r\n      "Content-Type: application/json"`;
    const bodyLine = c.method === 'GET' ? '' : `\r\n  CURLOPT_POSTFIELDS => '${body.replace(/'/g, "\\'")}',`;
    const methodLine = c.method === 'GET' ? '' : `\r\n  CURLOPT_CUSTOMREQUEST => '${c.method}',`;
    return `<?php\n$ch = curl_init('${qsUrl}');\ncurl_setopt_array($ch, [\r\n  CURLOPT_RETURNTRANSFER => true,\r\n  CURLOPT_HTTPHEADER => [\r\n      ${headers}\r\n  ],${methodLine}${bodyLine}\r\n]);\n$res = curl_exec($ch);\ncurl_close($ch);\necho $res;`;
  }
  return '';
}
const SNIP_LANGS = [['curl', 'cURL'], ['js', 'JavaScript'], ['python', 'Python'], ['php', 'PHP']];
function apiBox(c) {
  if (!c) return '';
  const url = location.origin + c.path;
  const cleanShown = url.replace(/[?&]+$/, '');
  const shown = c.method === 'GET' ? cleanShown + (cleanShown.includes('?') ? '&' : '?') + 'apikey=YOUR_KEY' : url;
  const cp = (label, getText) => el('button', { class: 'sm', onclick: e => { navigator.clipboard.writeText(typeof getText === 'function' ? getText() : getText); const t = e.target; t.textContent = 'Copied'; setTimeout(() => t.textContent = label, 1200); } }, label);
  const timing = c.ms != null
    ? el('span', { class: 'pill' + (c.status >= 400 ? ' bad' : ''), style: 'margin-left:8px;font-size:11px' }, `${c.status || 200} · ${c.ms} ms`)
    : '';
  // language tabs for the code snippet
  const codePre = el('pre', { class: 'json mono snip', style: 'white-space:pre-wrap;word-break:break-word;margin:0' });
  let lang = 'curl';
  try { lang = localStorage.getItem('lb_snip_lang') || 'curl'; } catch (e) {}
  if (!SNIP_LANGS.some(l => l[0] === lang)) lang = 'curl';
  const paint = () => { codePre.textContent = snippetFor(lang, c, url); tabs.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.lang === lang)); };
  const tabs = el('div', { class: 'snip-tabs' }, SNIP_LANGS.map(([id, label]) =>
    el('button', { class: 'snip-tab' + (id === lang ? ' on' : ''), type: 'button', 'data-lang': id, onclick: () => { lang = id; try { localStorage.setItem('lb_snip_lang', id); } catch (e) {} paint(); } }, label)));
  paint();
  return el('div', { class: 'card apibox' },
    el('div', { class: 'bar' }, el('span', {}, 'API request', timing), el('span', { class: 'actions' }, c.method === 'GET' ? cp('Copy URL', fullKey(url)) : cp('Copy URL', url), cp('Copy snippet', () => snippetFor(lang, c, url)))),
    el('pre', { class: 'json mono', style: 'white-space:pre-wrap;word-break:break-all;margin:0' }, el('span', { class: 'tok-m' }, c.method), ' ', el('span', { class: 'tok-u' }, shown), c.json ? '\n' + JSON.stringify(c.json, null, 2) : ''),
    el('div', { class: 'snip-wrap' }, el('div', { class: 'snip-head' }, el('span', {}, 'Use this in your app'), tabs), codePre));
}
const errBox = (t, m) => el('div', { class: 'card err' }, el('b', {}, t), m);

/* key handling */
async function checkKey(show) {
  const s = $('#keystate'); if (!getKey()) { s.textContent = ''; return; }
  try { await api('/v1/files'); s.textContent = 'Key works'; s.className = 'keystate ok'; refreshUsage(); }
  catch (e) { s.textContent = e.status === 401 ? 'Key rejected' : 'Server error'; s.className = 'keystate bad'; }
}
/* ---------- toasts ---------- */
function toast(msg, kind = '') {
  const t = el('div', { class: 'toast ' + kind }, msg);
  $('#toasts').append(t);
  setTimeout(() => { t.classList.add('out'); setTimeout(() => t.remove(), 220); }, 2600);
}

/* ---------- theme ---------- */
const THEME_KEY = 'lb_theme';
function applyTheme(t) {
  document.documentElement.dataset.theme = t;
  try { localStorage.setItem(THEME_KEY, t); } catch {}
  const b = $('#themebtn');
  if (b) {
    b.innerHTML = t === 'dark'
      ? '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
      : '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
    b.setAttribute('aria-pressed', String(t === 'dark'));
  }
}
applyTheme(document.documentElement.dataset.theme || 'dark');
$('#themebtn').addEventListener('click', () => {
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  applyTheme(next);
  toast(next === 'dark' ? 'Dark mode on' : 'Light mode on');
});

/* ---------- mobile nav ---------- */
function closeNav() { document.body.classList.remove('navopen'); $('#navtoggle').setAttribute('aria-expanded', 'false'); }
$('#navtoggle').addEventListener('click', () => {
  const openNow = document.body.classList.toggle('navopen');
  $('#navtoggle').setAttribute('aria-expanded', String(openNow));
  if (openNow) setTimeout(() => $('#navq')?.focus(), 60);
});
document.addEventListener('click', e => {
  if (document.body.classList.contains('navopen') && !e.target.closest('nav') && !e.target.closest('#navtoggle')) closeNav();
});

/* ---------- command palette ---------- */
const PAL = el('div', { class: 'palette', hidden: '', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Search tools' });
const palInput = el('input', { type: 'text', placeholder: 'Jump to a tool…', 'aria-label': 'Search tools', autocomplete: 'off', spellcheck: 'false' });
const palResults = el('div', { class: 'results', role: 'listbox' });
PAL.append(el('div', { class: 'box' }, palInput, palResults,
  el('div', { class: 'foot' }, el('span', {}, '↑↓ to move'), el('span', {}, '↵ to open'), el('span', {}, 'esc to close'))));
document.body.append(PAL);
let palHits = [], palSel = 0;

function palRender() {
  const q = palInput.value.trim().toLowerCase();
  palHits = TOOLS.filter(t => !q || (t.name + ' ' + t.g + ' ' + (t.desc || '')).toLowerCase().includes(q)).slice(0, 40);
  palSel = 0;
  palResults.replaceChildren();
  if (!palHits.length) { palResults.append(el('div', { class: 'empty', style: 'padding:14px' }, 'Nothing matches that.')); return; }
  palHits.forEach((t, i) => {
    const name = el('span', {});
    if (q) {
      const idx = t.name.toLowerCase().indexOf(q);
      if (idx >= 0) name.append(t.name.slice(0, idx), el('mark', {}, t.name.slice(idx, idx + q.length)), t.name.slice(idx + q.length));
      else name.append(t.name);
    } else name.append(t.name);
    const row = el('button', { class: 'res', role: 'option', 'aria-selected': String(i === palSel), onclick: () => palPick(i) }, name, el('span', { class: 'g' }, t.g));
    palResults.append(row);
  });
}
function palMove(d) {
  if (!palHits.length) return;
  palSel = (palSel + d + palHits.length) % palHits.length;
  [...palResults.children].forEach((c, i) => c.setAttribute('aria-selected', String(i === palSel)));
  palResults.children[palSel]?.scrollIntoView({ block: 'nearest' });
}
function palPick(i) {
  const t = palHits[i];
  if (!t) return;
  closePal();
  open(t.id);
  closeNav();
  toast(t.g + ' · ' + t.name);
}
function openPal() {
  PAL.hidden = false;
  palInput.value = '';
  palRender();
  setTimeout(() => palInput.focus(), 20);
}
function closePal() { PAL.hidden = true; }
$('#palettebtn').addEventListener('click', openPal);
PAL.addEventListener('click', e => { if (e.target === PAL) closePal(); });
palInput.addEventListener('input', palRender);
palInput.addEventListener('keydown', e => {
  if (e.key === 'ArrowDown') { e.preventDefault(); palMove(1); }
  else if (e.key === 'ArrowUp') { e.preventDefault(); palMove(-1); }
  else if (e.key === 'Enter') { e.preventDefault(); palPick(palSel); }
  else if (e.key === 'Escape') { e.preventDefault(); closePal(); }
});

/* ---------- keyboard shortcuts ---------- */
document.addEventListener('keydown', e => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || '');
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); PAL.hidden ? openPal() : closePal(); return; }
  if (e.key === 'Escape' && !PAL.hidden) { closePal(); return; }
  if (!typing && e.key === '/') { e.preventDefault(); ($('#homeq') || $('#navq'))?.focus(); return; }
  if (!typing && e.key === '?') { e.preventDefault(); toast('Ctrl K search · / filter · Esc close'); }
});

/* ---------- Ntandomods promo voices (floating speaker widget) ---------- */
function initPromoVoices() {
  const clips = window.LB_PROMO_VOICES || [];
  if (!clips.length || document.getElementById('lbVoiceFab')) return;
  let idx = 0, playing = false, musicOn = true;
  let audio = new Audio(); audio.preload = 'auto';
  let bed = null;
  if (window.LB_PROMO_MUSIC) { bed = new Audio(window.LB_PROMO_MUSIC); bed.loop = true; bed.volume = 0.16; bed.preload = 'auto'; }
  const cap = el('div', { class: 'voice-cap', 'aria-live': 'polite' });
  const fab = el('button', { class: 'voice-fab', id: 'lbVoiceFab', type: 'button', 'aria-label': 'Hear a Ntandomods promo voice', title: 'Hear Ntandomods' },
    el('span', { class: 'vf-ico', 'aria-hidden': 'true' }, '🔊'),
    el('span', { class: 'vf-txt' }, 'Ntandomods'),
    el('span', { class: 'vf-eq', 'aria-hidden': 'true' }, el('i'), el('i'), el('i'), el('i')));
  const stopBed = () => { if (!bed) return; try { bed.pause(); } catch (e) {} };
  const startBed = () => {
    if (!bed || !musicOn) return;
    try { bed.volume = 0.16; bed.currentTime = 0; const p = bed.play(); if (p && p.catch) p.catch(() => {}); } catch (e) {}
  };
  const stop = () => { playing = false; try { audio.pause(); } catch (e) {} stopBed(); fab.classList.remove('playing'); cap.classList.remove('on'); };
  const playClip = n => {
    idx = (n + clips.length) % clips.length;
    const c = clips[idx];
    try { audio.pause(); } catch (e) {}
    audio = new Audio(c.src);
    audio.onended = () => { stopBed(); cap.classList.remove('on'); fab.classList.remove('playing'); playing = false; };
    audio.play().then(() => {
      playing = true; fab.classList.add('playing'); cap.classList.add('on');
      startBed();
      cap.replaceChildren(
        el('span', { class: 'vc-tag' }, '🐞 ' + c.label + ' · ' + c.voice),
        el('span', { class: 'vc-text' }, '“' + c.text + '”'),
        el('span', { class: 'vc-ctrls' },
          el('button', { type: 'button', title: musicOn ? 'Mute background music' : 'Unmute background music', onclick: e => { musicOn = !musicOn; e.target.textContent = musicOn ? '♫' : '🔇'; if (musicOn && playing) startBed(); else stopBed(); } }, musicOn ? '♫' : '🔇'),
          el('button', { type: 'button', title: 'Next promo', onclick: () => playClip(idx + 1) }, '⏭'),
          el('button', { type: 'button', title: 'Stop', onclick: stop }, '✕')));
      const t = setTimeout(() => { if (playing) playClip(idx + 1); }, Math.max(4000, ((audio.duration && isFinite(audio.duration)) ? audio.duration : 10) * 1000 + 600));
      audio.onended = () => { clearTimeout(t); stopBed(); cap.classList.remove('on'); fab.classList.remove('playing'); playing = false; };
    }).catch(() => { toast('Tap again to allow sound', 'bad'); });
  };
  const romanticIndex = () => Math.max(0, clips.findIndex(c => /romantic/i.test(c.label)));
  fab.addEventListener('click', () => { if (playing) stop(); else playClip(romanticIndex()); });
  const wrap = el('div', { class: 'voice-widget' }, cap, fab);
  document.body.append(wrap);
  // one subtle mention in the hero CTA row on the home page
  const watchHero = () => {
    const cta = document.querySelector('.home .herocta');
    if (!cta || cta.querySelector('.cta-voice')) return;
    const b = el('button', { class: 'cta alt cta-voice', type: 'button', title: 'Play a Ntandomods promo', onclick: () => playClip(romanticIndex()) }, '💗 Hear Ntandomods');
    cta.append(b);
  };
  watchHero();
  window.addEventListener('hashchange', () => setTimeout(watchHero, 60));
}

/* ---------- boot ---------- */
(function initLang() {
  const sel = document.createElement('select');
  sel.id = 'langsel'; sel.className = 'langsel'; sel.setAttribute('aria-label', 'Language');
  sel.title = 'Language';
  for (const [code, name] of LANGS) { const o = document.createElement('option'); o.value = code; o.textContent = name; sel.append(o); }
  sel.value = LANG;
  sel.addEventListener('change', () => setLang(sel.value));
  const tb = $('#themebtn'); if (tb && tb.parentNode) tb.parentNode.insertBefore(sel, tb);
  applyStaticI18n();
})();
$('#apikey').value = getKey();
$('#freekeybtn')?.addEventListener('click', e => getFreeKey(e.target));
keyChanged();
$('#keyform').addEventListener('submit', e => {
  e.preventDefault();
  const k = $('#apikey').value.trim();
  localStorage.setItem('ladybug_key', k);
  toast(k ? 'API key saved' : 'API key cleared', k ? 'ok' : '');
  keyChanged();
});
/* ---------- RapidAPI catalog (owner-only providers): tools are generated from /ui/rapid_catalog.json ---------- */
async function loadRapidTools() {
  try {
    const r = await fetch('/ui/rapid_catalog.json?v=3.4.0');
    if (!r.ok) return;
    const cat = await r.json();
    for (const [pid, p] of Object.entries(cat)) {
      GROUP_INFO[p.group] = p.blurb + ' (owner only)';
      for (const t of p.tools) {
        const fields = t.params.map(f => {
          const def = f.default !== undefined ? String(f.default) : (f.required ? f.example : undefined);
          const label = f.k + (f.required ? ' *' : '');
          if (f.type === 'boolean') return S(f.k, label, [['', 'Default'], ['true', 'Yes'], ['false', 'No']], { def: def === undefined ? '' : String(def).toLowerCase() });
          if (f.type === 'number') return { k: f.k, label, type: 'number', def: def !== undefined ? +def : undefined, ph: f.example };
          if (f.type === 'json') return { k: f.k, label: label + ' (JSON)', type: 'textarea', def, ph: f.example };
          return T(f.k, label, { def, ph: f.example });
        });
        const base = `/v1/rapid/${pid}/${t.id}`;
        TOOLS.push({ g: p.group, id: `r-${pid}-${t.id}`, name: t.name, desc: (t.desc || t.name).split('\n')[0], fields, submit: 'Run',
          run: async v => {
            const clean = Object.fromEntries(Object.entries(v).filter(([, x]) => x !== '' && x != null));
            const res = t.method === 'POST' ? await api(base, { method: 'POST', json: clean }) : await api(base + '?' + qs(clean));
            if (res && res.blob) { const img = (res.type || '').startsWith('image/'); return img ? { kind: 'image', data: { blob: res.blob, name: `${t.id}.png` } } : { kind: 'audio', data: { blob: res.blob, name: `${t.id}.mp3` } }; }
            if (res && typeof res.result === 'string') return { kind: 'text', data: { text: res.result } };
            return { kind: 'json', data: res };
          } });
      }
    }
  } catch (e) { /* the console still works without the catalog */ }
}

loadRapidTools().finally(() => { buildNav(); open(location.hash.slice(1)); checkKey(); refreshUsage(); refreshFreeKeyButton(); initPromoVoices(); });
window.addEventListener('hashchange', () => open(location.hash.slice(1)));

/* ---------- live API status (real /health ping, no made-up numbers) ---------- */
async function pingApi() {
  const pill = $('#statuspill'), txt = $('#statustext');
  if (!pill) return;
  const t0 = performance.now();
  try {
    const r = await fetch('/health', { cache: 'no-store' });
    if (!r.ok) throw new Error(String(r.status));
    pill.dataset.state = 'ok'; txt.textContent = `Online · ${Math.round(performance.now() - t0)} ms`;
  } catch { pill.dataset.state = 'bad'; txt.textContent = 'Unreachable'; }
}
$('#statuspill')?.addEventListener('click', pingApi);
pingApi(); setInterval(pingApi, 60000);
