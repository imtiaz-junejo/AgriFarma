// Custom JavaScript for AgriFarma
document.addEventListener('DOMContentLoaded', function() {
    console.log('AgriFarma loaded');

    // Scroll reveal animations using IntersectionObserver
    const revealTargets = document.querySelectorAll('.reveal, .fade-in-up, .service-card, .team-card, .card');
    const io = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('in-view');
                io.unobserve(entry.target);
            }git add README.md
            git commit -m "first commit"
            git branch -M main
        });
    }, { threshold: 0.15 });

    revealTargets.forEach(el => io.observe(el));

    // Carousel enhancements: caption animations and hover pause
    const hero = document.querySelector('#heroCarousel');
    if (hero) {
        const bsCarousel = bootstrap.Carousel.getOrCreateInstance(hero, { interval: 5000, ride: true, pause: 'hover', touch: true, wrap: true });

        const applyCaptionAnim = () => {
            hero.querySelectorAll('.carousel-caption').forEach(c => c.classList.remove('caption-show'));
            const active = hero.querySelector('.carousel-item.active .carousel-caption');
            if (active) active.classList.add('caption-show');
        };

        hero.addEventListener('slid.bs.carousel', applyCaptionAnim);
        // initial run after load
        setTimeout(applyCaptionAnim, 50);
    }

    // Navbar stays solid - no scroll animations (LinkedIn style)
    // Removed scroll-based navbar changes for consistent appearance

    // Enable Bootstrap tooltips if present
    if (window.bootstrap && bootstrap.Tooltip) {
        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => new bootstrap.Tooltip(el));
    }
});