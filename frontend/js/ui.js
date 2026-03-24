const UI = {
    showSection(sectionId) {
        document.querySelectorAll('.auth-section').forEach(section => {
            section.classList.remove('active');
        });
        const target = document.getElementById(sectionId);
        if (target) {
            target.classList.add('active');
        }
        // Clear previous messages
        this.hideMessage();
    },

    togglePasswordVisibility(inputId, iconElement) {
        const input = document.getElementById(inputId);
        if (input.type === 'password') {
            input.type = 'text';
            iconElement.textContent = '👁️';
        } else {
            input.type = 'password';
            iconElement.textContent = '🙈';
        }
    },

    updatePasswordStrength(password) {
        const meter = document.querySelector('.strength-bar');
        const text = document.querySelector('.strength-text');
        let strength = 0;

        if (password.length >= 8) strength++;
        if (/[A-Z]/.test(password)) strength++;
        if (/[0-9]/.test(password)) strength++;
        if (/[^A-Za-z0-9]/.test(password)) strength++;

        meter.className = 'strength-bar';
        if (strength === 0) {
            meter.style.width = '0%';
            text.textContent = '';
        } else if (strength <= 2) {
            meter.classList.add('weak');
            text.textContent = 'Weak';
        } else if (strength === 3) {
            meter.classList.add('medium');
            text.textContent = 'Medium';
        } else {
            meter.classList.add('strong');
            text.textContent = 'Strong';
        }
    },

    showMessage(text, type = 'error') {
        const container = document.getElementById('message-container');
        container.textContent = text;
        container.className = `message ${type}-message`;
        container.style.display = 'block';
    },

    hideMessage() {
        const container = document.getElementById('message-container');
        if (container) container.style.display = 'none';
    },

    showLogoutConfirmation() {
        const modal = document.getElementById('logout-modal');
        modal.style.display = 'flex';
    },

    hideLogoutConfirmation() {
        const modal = document.getElementById('logout-modal');
        modal.style.display = 'none';
    }
};

window.UI = UI;
