(function() {


    var throttle = function(func, limit) {
        var inThrottle
        return function () {
            var args = arguments
            var context = this
            if (!inThrottle) {
                func.apply(context, args)
                inThrottle = true
                setTimeout(function() {
                    inThrottle = false;
                }, limit);
            }
        }
    }



    // smooth scrolling
    var anchorLinks = [].slice.call(document.querySelectorAll('a[href^="#"]'));

    anchorLinks.forEach(function (el) {
        el.addEventListener('click', function(event) {
            var id = el.getAttribute('href')
            var target =  document.querySelector(id);
            if (id && target) {
                event.preventDefault();
                target.scrollIntoView({behavior: 'smooth'});
            }
        })
    });


    // var workheadlines = [].slice.call(document.querySelectorAll('.work-headlines'));

    // workheadlines.forEach(function (el) {

    // });
    var bodyEl = document.querySelector("body");
    window.addEventListener('scroll', function() {
        if (document.documentElement.scrollTop > 50) {
            bodyEl.classList.add("is-scrolled");
        } else {
            bodyEl.classList.remove('is-scrolled');
        }
    });







    var workItems = [].slice.call(document.querySelectorAll('.work-headline'));
    workItems.forEach(function(el) {
        el.addEventListener('mouseover', function() {
            document.querySelector('body').classList.add('has-work-active');
        });
        el.addEventListener('mouseout', function () {
            document.querySelector('body').classList.remove('has-work-active');
        });
    });


    var working = document.querySelector('#working');
    function onScroll() {
        if (working) {
            bodyEl.classList.toggle('is-inverted', working.getBoundingClientRect().top < window.innerHeight - 200);
        }
        // Math.ceil: scrollY can be fractional on high-DPI screens
        bodyEl.classList.toggle('is-at-bottom', Math.ceil(window.scrollY + window.innerHeight) >= document.documentElement.scrollHeight);
    }

    window.addEventListener('scroll', throttle(onScroll, 100), { passive: true });
    onScroll();

})();
