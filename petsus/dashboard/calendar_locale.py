"""Tradução dos rótulos internos do calendário do Streamlit 1.62."""
from __future__ import annotations

import json

import streamlit.components.v1 as components


CALENDAR_TRANSLATIONS = {
    "Date range": "Período",
    "Select...": "Selecionar...",
    "Select…": "Selecionar...",
    "Quick select a date range": "Selecionar um período",
    "Choose date": "Escolher data",
    "Choose date range": "Escolher período",
    "Clear date": "Limpar data",
    "Clear dates": "Limpar datas",
    "Today": "Hoje",
    "Yesterday": "Ontem",
    "Past Week": "Última semana",
    "Past Month": "Último mês",
    "Past 3 Months": "Últimos 3 meses",
    "Past 6 Months": "Últimos 6 meses",
    "Past Quarter": "Último trimestre",
    "Past Year": "Último ano",
    "Past 2 Years": "Últimos 2 anos",
    "Last 7 days": "Últimos 7 dias",
    "Last 30 days": "Últimos 30 dias",
    "This week": "Esta semana",
    "This month": "Este mês",
    "This year": "Este ano",
    "Use arrow keys to navigate dates. Enter to select. Escape to close.":
        "Use as setas para navegar pelas datas. Enter para selecionar. Esc para fechar.",
}

TABLE_TRANSLATIONS = {
    "Sort ascending": "Ordenar em ordem crescente",
    "Sort descending": "Ordenar em ordem decrescente",
    "Clear sort": "Limpar ordenação",
    "Statistics": "Estatísticas", "Format": "Formato",
    "Autosize": "Ajustar largura automaticamente",
    "Autosize all columns": "Ajustar largura de todas as colunas",
    "Pin column": "Fixar coluna", "Unpin column": "Desafixar coluna",
    "Hide column": "Ocultar coluna", "Show column": "Mostrar coluna",
    "Show all columns": "Mostrar todas as colunas",
    "Reset": "Redefinir", "Default": "Padrão", "Automatic": "Automático",
    "Number": "Número", "Integer": "Inteiro", "Decimal": "Decimal",
    "Percent": "Porcentagem", "Percentage": "Porcentagem",
    "Scientific": "Notação científica", "Engineering": "Notação de engenharia",
    "Compact": "Compacto", "Currency": "Moeda", "Accounting": "Contábil",
    "Date": "Data", "Time": "Hora", "Datetime": "Data e hora",
    "Duration": "Duração", "Relative": "Relativo", "Localized": "Localizado",
    "Count": "Contagem", "Total": "Total", "Sum": "Soma",
    "Mean": "Média", "Average": "Média", "Median": "Mediana",
    "Min": "Mínimo", "Max": "Máximo", "Minimum": "Mínimo", "Maximum": "Máximo",
    "Std dev": "Desvio padrão", "Standard deviation": "Desvio padrão",
    "Unique": "Valores distintos", "Distinct": "Valores distintos",
    "Missing": "Ausentes", "Empty": "Vazios", "Non-empty": "Preenchidos",
    "True": "Verdadeiro", "False": "Falso", "No data": "Sem dados",
    "Copy": "Copiar", "Copy column name": "Copiar nome da coluna",
    "Column menu": "Menu da coluna", "Button action menu": "Menu de ações",
    "Plain": "Simples", "Dollar": "Dólar", "Euro": "Euro", "Yen": "Iene",
    "Calendar": "Calendário", "Distance": "Tempo relativo",
    "25th percentile": "Percentil 25", "75th percentile": "Percentil 75",
    "Average length": "Comprimento médio", "Maximum length": "Comprimento máximo",
    "Minimum length": "Comprimento mínimo", "Range": "Amplitude",
    "Values": "Valores", "Based on sample": "Com base em uma amostra",
    "Show/hide columns": "Mostrar/ocultar colunas",
    "Download as CSV": "Baixar como CSV",
    "Search": "Pesquisar",
    "Previous Result": "Resultado anterior",
    "Next Result": "Próximo resultado",
    "Close Search": "Fechar pesquisa",
    "Type to search": "Digite para pesquisar",
}

WIDGET_TRANSLATIONS = {
    "Choose an option": "Escolher uma opção",
    "Choose options": "Escolher opções",
    "Choose or add an option": "Escolher ou adicionar uma opção",
    "Choose or add options": "Escolher ou adicionar opções",
    "Add an option": "Adicionar uma opção",
    "Add options": "Adicionar opções",
    "No options to select": "Nenhuma opção disponível",
    "No options to select.": "Nenhuma opção disponível.",
}


def render_calendar_portuguese() -> None:
    """Traduz controles nativos sem alterar valores das células."""
    runtime = """(() => {
        if (window.__dashjusPortugueseMenus) return;
        window.__dashjusPortugueseMenus = true;
        const translations = TRANSLATIONS;
        const dictionary = new Map(Object.entries(translations).map(([a,b]) => [a.toLowerCase(), b]));
        const translate = value => {
            const key = value.trim().toLowerCase();
            if (dictionary.has(key)) return value.replace(value.trim(), dictionary.get(key));
            const resultText = value.trim().match(/^(\\d+) results?$/i);
            if (resultText) return value.replace(value.trim(), `${resultText[1]} resultado${resultText[1] === '1' ? '' : 's'}`);
            const resultPosition = value.trim().match(/^(\\d+) of (over 1000|\\d+ results?)$/i);
            if (resultPosition) {
                const total = resultPosition[2].toLowerCase() === 'over 1000'
                    ? 'mais de 1000'
                    : resultPosition[2].replace(/results?/i, match => match.toLowerCase() === 'result' ? 'resultado' : 'resultados');
                return value.replace(value.trim(), `${resultPosition[1]} de ${total}`);
            }
            return value;
        };
        const refresh = () => {
            document.querySelectorAll('[data-testid^="stDateInput"], [data-testid="stSelectbox"], [data-testid="stMultiSelect"], [data-testid="stRadio"], [data-testid="stDataFrameResizable"], [data-testid="stDataFrameColumnMenu"], [data-testid="stDataFrameColumnFormattingMenu"], [data-testid="stDataFrameStatisticsMenu"], [data-testid="stDataFrameButtonActionMenu"]').forEach(root => {
                const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
                let node;
                while ((node = walker.nextNode())) {
                    const next = translate(node.nodeValue);
                    if (next !== node.nodeValue) node.nodeValue = next;
                }
                [root, ...root.querySelectorAll('[aria-label], [title], [placeholder]')].forEach(element => {
                    ['aria-label', 'title', 'placeholder'].forEach(attribute => {
                        const value = element.getAttribute(attribute);
                        if (value === null) return;
                        const next = translate(value);
                        if (next !== value) element.setAttribute(attribute, next);
                    });
                });
            });
        };
        let pending = false;
        const observer = new MutationObserver(() => {
            if (pending) return;
            pending = true;
            requestAnimationFrame(() => { pending = false; refresh(); });
        });
        observer.observe(document.body, {childList:true, subtree:true, characterData:true,
            attributes:true, attributeFilter:['aria-label', 'title', 'placeholder']});
        refresh();

        const resetScrollTop = () => {
            try {
                window.scrollTo(0, 0);
                if (document.documentElement) document.documentElement.scrollTop = 0;
                if (document.body) document.body.scrollTop = 0;
                const targets = [
                    document.documentElement,
                    document.body,
                    document.querySelector('[data-testid="stAppViewContainer"]'),
                    document.querySelector('[data-testid="stMain"]'),
                    document.querySelector('[data-testid="stMainBlockContainer"]'),
                    document.querySelector('.main'),
                    document.querySelector('.block-container'),
                ];
                targets.filter(Boolean).forEach(el => {
                    el.scrollTop = 0;
                    el.scrollLeft = 0;
                    if (typeof el.scrollTo === 'function') {
                        el.scrollTo({top: 0, left: 0, behavior: 'instant'});
                    }
                });
                document.querySelectorAll('*').forEach(el => {
                    if (el.scrollTop > 0) el.scrollTop = 0;
                });
            } catch (err) {}
        };

        const startScrollEnforcement = () => {
            resetScrollTop();
            let elapsed = 0;
            const timer = setInterval(() => {
                resetScrollTop();
                elapsed += 50;
                if (elapsed >= 3000) clearInterval(timer);
            }, 50);
        };

        document.addEventListener('click', (e) => {
            const btn = e.target && e.target.closest && (
                e.target.closest('.st-key-portal_navigation button') ||
                e.target.closest('[data-testid="stSidebar"] button')
            );
            if (btn) startScrollEnforcement();
        }, true);

        let lastPageTitle = '';
        const navTitleObserver = new MutationObserver(() => {
            const heading = document.querySelector('.patient-page-title');
            const titleText = heading ? heading.textContent : '';
            if (titleText && titleText !== lastPageTitle) {
                lastPageTitle = titleText;
                startScrollEnforcement();
            }
        });
        navTitleObserver.observe(document.body, {childList: true, subtree: true, characterData: true});
    })();""".replace(
        "TRANSLATIONS",
        json.dumps(CALENDAR_TRANSLATIONS | TABLE_TRANSLATIONS | WIDGET_TRANSLATIONS, ensure_ascii=True),
    )
    # O observador precisa pertencer à página principal, não ao iframe transitório.
    payload = json.dumps(runtime, ensure_ascii=True).replace("<", "\\u003c")
    components.html(
        '<script>try {const doc = window.parent.document;'
        'const script = doc.createElement("script");'
        f'script.textContent = {payload};'
        'doc.body.appendChild(script); script.remove();'
        '} catch (error) {console.warn("Calendário: tradução indisponível.", error);}</script>',
        height=0, scrolling=False,
    )
