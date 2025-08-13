/**
 * DASHBOARD CARTÓRIO - SISTEMA MODERNO DE INTERAÇÕES
 * JavaScript avançado para funcionalidades do dashboard
 */

// Utilitários globais
const DashboardUtils = {
    // Formatação de datas
    formatDate(dateStr) {
        if (!dateStr) return null;
        const parts = dateStr.split('/');
        if (parts.length !== 3) return null;
        const [day, month, year] = parts;
        return new Date(year, month - 1, day);
    },

    // Formatação de data para exibição
    formatDateDisplay(date) {
        if (!date) return '';
        const day = String(date.getDate()).padStart(2, '0');
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const year = date.getFullYear();
        return `${day}/${month}/${year}`;
    },

    // Cálculo de diferença de dias
    daysDifference(date1, date2) {
        const timeDiff = date1 - date2;
        return Math.ceil(timeDiff / (1000 * 60 * 60 * 24));
    },

    // Debounce para otimização de performance
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    // Animações suaves
    animateElement(element, animationClass) {
        element.classList.add(animationClass);
        element.addEventListener('animationend', () => {
            element.classList.remove(animationClass);
        }, { once: true });
    },

    // Notificações toast
    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type} animate-slideInRight`;
        notification.innerHTML = `
      <div class="notification-content">
        <span class="notification-icon">${this.getNotificationIcon(type)}</span>
        <span class="notification-message">${message}</span>
        <button class="notification-close" onclick="this.parentElement.parentElement.remove()">×</button>
      </div>
    `;

        // Adicionar estilos se não existirem
        if (!document.getElementById('notification-styles')) {
            const styles = document.createElement('style');
            styles.id = 'notification-styles';
            styles.textContent = `
        .notification {
          position: fixed;
          top: 20px;
          right: 20px;
          min-width: 300px;
          max-width: 500px;
          padding: 1rem;
          border-radius: 0.75rem;
          box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1);
          z-index: 1000;
          background: white;
          border-left: 4px solid;
        }
        .notification-info { border-left-color: #3b82f6; }
        .notification-success { border-left-color: #10b981; }
        .notification-warning { border-left-color: #f59e0b; }
        .notification-error { border-left-color: #ef4444; }
        .notification-content {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }
        .notification-message { flex: 1; font-size: 0.9rem; }
        .notification-close {
          background: none;
          border: none;
          font-size: 1.2rem;
          cursor: pointer;
          padding: 0;
          width: 24px;
          height: 24px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
        }
      `;
            document.head.appendChild(styles);
        }

        document.body.appendChild(notification);

        // Auto-remove após 5 segundos
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 5000);
    },

    getNotificationIcon(type) {
        const icons = {
            info: '📘',
            success: '✅',
            warning: '⚠️',
            error: '❌'
        };
        return icons[type] || icons.info;
    }
};

// Sistema de gerenciamento de protocolos
const ProtocolManager = {
    init() {
        this.setupEventListeners();
        this.colorizeAllRows();
        this.setupFormValidation();
        this.setupTableInteractions();
        this.setupAdvancedFilters();
    },

    setupEventListeners() {
        // Listeners para inputs de prazo
        document.querySelectorAll('input[name="prazo"]').forEach(input => {
            input.addEventListener('input', this.debounce((e) => {
                this.recalculatePrazo(e.target);
            }, 300));
        });

        // Listeners para forms de prazo
        document.querySelectorAll('form[action*="atualizar-prazo"]').forEach(form => {
            form.addEventListener('submit', this.handlePrazoSubmit.bind(this));
        });

        // Listener para filtros de pesquisa
        const searchForm = document.querySelector('form[method="GET"]');
        if (searchForm) {
            searchForm.addEventListener('submit', this.handleSearchSubmit.bind(this));
        }
    },

    debounce: DashboardUtils.debounce,

    recalculatePrazo(input) {
        const protocoloId = input.id.split('-')[2];
        const dtProtocoloStr = input.dataset.dtProtocolo;

        if (!dtProtocoloStr) return;

        let prazo = parseInt(input.value, 10);
        if (isNaN(prazo) || prazo < 0) {
            prazo = 0;
            input.value = 0;
        }

        // Calcular nova data de exigência
        const novaDataExigencia = this.calculateBusinessDays(dtProtocoloStr, prazo);
        const dataExigenciaCell = document.getElementById(`data-exigencia-${protocoloId}`);

        if (dataExigenciaCell && novaDataExigencia) {
            dataExigenciaCell.textContent = DashboardUtils.formatDateDisplay(novaDataExigencia);

            // Recolorir a linha
            this.colorizeRow(protocoloId);

            // Feedback visual no input
            input.classList.add('animate-pulse');
            setTimeout(() => input.classList.remove('animate-pulse'), 600);
        }
    },

    calculateBusinessDays(startDateStr, businessDays) {
        let currentDate = new Date(startDateStr + 'T00:00:00');
        let daysAdded = 0;

        while (daysAdded < businessDays) {
            currentDate.setDate(currentDate.getDate() + 1);
            const dayOfWeek = currentDate.getDay();

            // Se não é fim de semana (0 = domingo, 6 = sábado)
            if (dayOfWeek !== 0 && dayOfWeek !== 6) {
                daysAdded++;
            }
        }

        return currentDate;
    },

    colorizeAllRows() {
        const rows = document.querySelectorAll('tr[id^="linha-protocolo-"]');
        rows.forEach(row => {
            const protocoloId = row.id.split('-')[2];
            this.colorizeRow(protocoloId);
        });
    },

    colorizeRow(protocoloId) {
        const row = document.getElementById(`linha-protocolo-${protocoloId}`);
        const dataExigenciaCell = document.getElementById(`data-exigencia-${protocoloId}`);

        if (!row || !dataExigenciaCell || !dataExigenciaCell.textContent) return;

        const dataExigencia = DashboardUtils.formatDate(dataExigenciaCell.textContent);
        if (!dataExigencia) return;

        const hoje = new Date();
        hoje.setHours(0, 0, 0, 0);

        const diffDays = DashboardUtils.daysDifference(dataExigencia, hoje);

        // Remove classes antigas
        row.classList.remove('row-status-danger', 'row-status-warning', 'row-status-success');

        // Adiciona classe baseada no status
        if (diffDays < 0) {
            row.classList.add('row-status-danger');
            this.addStatusIndicator(row, 'Prazo vencido', 'offline');
        } else if (diffDays <= 3) {
            row.classList.add('row-status-warning');
            this.addStatusIndicator(row, 'Vence em breve', 'warning');
        } else {
            row.classList.add('row-status-success');
            this.addStatusIndicator(row, 'No prazo', 'online');
        }
    },

    addStatusIndicator(row, tooltip, status) {
        const firstCell = row.querySelector('td:first-child');
        if (firstCell) {
            // Remove indicador anterior se existir
            const existingIndicator = firstCell.querySelector('.status-indicator');
            if (existingIndicator) {
                existingIndicator.remove();
            }

            // Adiciona novo indicador
            const indicator = document.createElement('span');
            indicator.className = `status-indicator ${status}`;
            indicator.title = tooltip;
            indicator.style.marginRight = '0.5rem';

            firstCell.insertBefore(indicator, firstCell.firstChild);
        }
    },

    handlePrazoSubmit(e) {
        e.preventDefault();
        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;

        // Feedback visual durante o envio
        submitBtn.textContent = 'Salvando...';
        submitBtn.disabled = true;
        submitBtn.classList.add('loading-skeleton');

        // Simular envio (você pode substituir por fetch para AJAX)
        setTimeout(() => {
            // Aqui você faria o fetch real
            form.submit();
        }, 500);
    },

    handleSearchSubmit(e) {
        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');

        // Feedback visual
        submitBtn.classList.add('animate-pulse');

        // Validar se pelo menos um campo foi preenchido
        const protocolo = form.querySelector('input[name="q_protocolo"]').value.trim();
        const funcionario = form.querySelector('input[name="q_funcionario"]').value.trim();

        if (!protocolo && !funcionario) {
            e.preventDefault();
            DashboardUtils.showNotification('Por favor, preencha pelo menos um campo de pesquisa.', 'warning');
            submitBtn.classList.remove('animate-pulse');
            return;
        }

        DashboardUtils.showNotification('Pesquisando protocolos...', 'info');
    },

    setupFormValidation() {
        // Validação em tempo real para campos numéricos
        document.querySelectorAll('input[type="number"]').forEach(input => {
            input.addEventListener('input', function () {
                if (this.value < 0) {
                    this.value = 0;
                    DashboardUtils.showNotification('O valor não pode ser negativo.', 'warning');
                }
            });
        });

        // Validação para campos de protocolo
        document.querySelectorAll('input[name="q_protocolo"]').forEach(input => {
            input.addEventListener('input', function () {
                // Remove caracteres não numéricos
                this.value = this.value.replace(/[^0-9]/g, '');
            });
        });
    },

    setupTableInteractions() {
        // Highlight ao hover nas linhas da tabela
        document.querySelectorAll('.table-modern tbody tr').forEach(row => {
            row.addEventListener('mouseenter', function () {
                DashboardUtils.animateElement(this, 'animate-fadeInUp');
            });
        });

        // Tornar linhas clicáveis (opcional)
        document.querySelectorAll('tr[id^="linha-protocolo-"]').forEach(row => {
            row.style.cursor = 'pointer';
            row.addEventListener('click', function (e) {
                // Só ativa se não clicou em um input ou botão
                if (!e.target.matches('input, button')) {
                    this.classList.toggle('selected-row');

                    // Você pode expandir funcionalidade aqui (mostrar detalhes, etc.)
                }
            });
        });

        // Adicionar estilos para linha selecionada
        if (!document.getElementById('table-interaction-styles')) {
            const styles = document.createElement('style');
            styles.id = 'table-interaction-styles';
            styles.textContent = `
        .selected-row {
          background: linear-gradient(135deg, var(--primary-50) 0%, var(--primary-100) 100%) !important;
          transform: scale(1.002) !important;
          box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15) !important;
        }
      `;
            document.head.appendChild(styles);
        }
    },

    setupAdvancedFilters() {
        // Filtro rápido por status
        this.createQuickFilters();

        // Pesquisa em tempo real (opcional)
        this.setupRealTimeSearch();
    },

    createQuickFilters() {
        const tableContainer = document.querySelector('.table-container-modern');
        if (!tableContainer) return;

        const filterContainer = document.createElement('div');
        filterContainer.className = 'quick-filters-container';
        filterContainer.innerHTML = `
      <div class="quick-filters">
        <h6>Filtros Rápidos:</h6>
        <div class="filter-buttons">
          <button class="btn-sm-modern btn-outline-modern filter-btn active" data-filter="all">
            Todos
          </button>
          <button class="btn-sm-modern btn-outline-modern filter-btn" data-filter="danger">
            Vencidos
          </button>
          <button class="btn-sm-modern btn-outline-modern filter-btn" data-filter="warning">
            A Vencer
          </button>
          <button class="btn-sm-modern btn-outline-modern filter-btn" data-filter="success">
            No Prazo
          </button>
        </div>
      </div>
    `;

        // Adicionar estilos
        if (!document.getElementById('quick-filters-styles')) {
            const styles = document.createElement('style');
            styles.id = 'quick-filters-styles';
            styles.textContent = `
        .quick-filters-container {
          padding: 1rem;
          background: var(--secondary-50);
          border-bottom: 1px solid var(--secondary-200);
        }
        .quick-filters h6 {
          margin: 0 0 0.75rem 0;
          color: var(--secondary-700);
          font-weight: 600;
        }
        .filter-buttons {
          display: flex;
          gap: 0.5rem;
          flex-wrap: wrap;
        }
        .filter-btn.active {
          background: var(--primary-500) !important;
          color: white !important;
          border-color: var(--primary-500) !important;
        }
      `;
            document.head.appendChild(styles);
        }

        tableContainer.insertBefore(filterContainer, tableContainer.firstChild);

        // Event listeners para os filtros
        filterContainer.querySelectorAll('.filter-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const filter = e.target.dataset.filter;
                this.applyQuickFilter(filter);

                // Atualizar botões ativos
                filterContainer.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
            });
        });
    },

    applyQuickFilter(filter) {
        const rows = document.querySelectorAll('tr[id^="linha-protocolo-"]');
        let visibleCount = 0;

        rows.forEach(row => {
            let shouldShow = false;

            switch (filter) {
                case 'all':
                    shouldShow = true;
                    break;
                case 'danger':
                    shouldShow = row.classList.contains('row-status-danger');
                    break;
                case 'warning':
                    shouldShow = row.classList.contains('row-status-warning');
                    break;
                case 'success':
                    shouldShow = row.classList.contains('row-status-success');
                    break;
            }

            if (shouldShow) {
                row.style.display = '';
                visibleCount++;
                DashboardUtils.animateElement(row, 'animate-fadeInUp');
            } else {
                row.style.display = 'none';
            }
        });

        // Mostrar contador de resultados
        DashboardUtils.showNotification(`${visibleCount} protocolo(s) encontrado(s)`, 'info');
    },

    setupRealTimeSearch() {
        // Implementação de pesquisa em tempo real seria aqui
        // Por enquanto mantendo a versão padrão do Django
    }
};

// Sistema de temas (opcional)
const ThemeManager = {
    init() {
        this.loadTheme();
        this.setupThemeToggle();
    },

    loadTheme() {
        const savedTheme = localStorage.getItem('dashboard-theme') || 'light';
        document.documentElement.setAttribute('data-theme', savedTheme);
    },

    setupThemeToggle() {
        // Implementação futura para troca de temas
    }
};

// Inicialização quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', function () {
    ProtocolManager.init();
    ThemeManager.init();

    // Feedback de carregamento concluído
    setTimeout(() => {
        DashboardUtils.showNotification('Dashboard carregado com sucesso!', 'success');
    }, 500);
});

// Expor no escopo global para uso em templates
window.DashboardUtils = DashboardUtils;
window.ProtocolManager = ProtocolManager;
