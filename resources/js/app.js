import terminal from './terminal';

document.addEventListener('alpine:init', () => {
    window.Alpine.data('terminal', terminal);
});
