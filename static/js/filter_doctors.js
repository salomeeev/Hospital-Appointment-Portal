// Client-side real-time doctor searching and category filtering

document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('doctor-search');
    const filterButtons = document.querySelectorAll('#dept-filter-group .dept-pill');
    const doctorCards = document.querySelectorAll('.doctor-card-item');
    const noMatchCard = document.getElementById('no-match-card');

    let activeDept = 'all';
    let searchQuery = '';

    // Check for department filter in URL query parameters
    const urlParams = new URLSearchParams(window.location.search);
    const urlDept = urlParams.get('department');
    if (urlDept) {
        activeDept = urlDept;
        // Mark the correct department button as active
        filterButtons.forEach(btn => {
            if (btn.getAttribute('data-dept').toLowerCase() === urlDept.toLowerCase()) {
                btn.classList.add('active');
            } else {
                btn.classList.remove('active');
            }
        });
    }

    // Search query listener
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            searchQuery = e.target.value.toLowerCase().trim();
            filterDoctors();
        });
    }

    // Category button listeners
    filterButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            // Remove active status from all pills
            filterButtons.forEach(b => b.classList.remove('active'));
            // Add active status to clicked pill
            this.classList.add('active');
            
            activeDept = this.getAttribute('data-dept');
            filterDoctors();
        });
    });

    // Initial filter run on page load
    filterDoctors();

    // Core Filtering Logic
    function filterDoctors() {
        let visibleCount = 0;

        doctorCards.forEach(card => {
            const cardName = card.getAttribute('data-name');
            const cardSpec = card.getAttribute('data-specialization');
            const cardDept = card.getAttribute('data-dept');

            // Category match check
            const deptMatches = (activeDept === 'all' || cardDept.toLowerCase() === activeDept.toLowerCase());
            
            // Search match check
            const searchMatches = (
                searchQuery === '' || 
                cardName.includes(searchQuery) || 
                cardSpec.includes(searchQuery)
            );

            if (deptMatches && searchMatches) {
                card.classList.remove('d-none');
                visibleCount++;
            } else {
                card.classList.add('d-none');
            }
        });

        // Toggle "No Match" notice card visibility
        if (visibleCount === 0 && doctorCards.length > 0) {
            noMatchCard.classList.remove('d-none');
        } else {
            noMatchCard.classList.add('d-none');
        }
    }
});
