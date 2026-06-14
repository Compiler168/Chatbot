document.addEventListener('DOMContentLoaded', () => {
    // Quick suggestion cards click handlers — match the actual CSS class in HTML
    const suggestionCards = document.querySelectorAll('.suggestion-card');
    
    suggestionCards.forEach(card => {
        card.addEventListener('click', () => {
            const query = card.getAttribute('data-query');
            if (query && window.app && window.app.handleSend) {
                // Send the query defined in the data attribute
                window.app.handleSend(query);
            }
        });
    });
});
