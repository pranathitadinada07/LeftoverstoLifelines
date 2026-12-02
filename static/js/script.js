/* =========================================================
   LEFTOVERS TO LIFELINES
   MAIN WEBSITE JAVASCRIPT
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    /* =====================================================
       MOBILE MENU
       ===================================================== */

    const mobileMenuBtn = document.getElementById("mobileMenuBtn");
    const mobileMenu = document.getElementById("mobileMenu");

    if (mobileMenuBtn && mobileMenu) {

        mobileMenuBtn.addEventListener("click", function () {
            mobileMenu.classList.toggle("active");
        });

        const mobileLinks = mobileMenu.querySelectorAll("a");

        mobileLinks.forEach(function (link) {
            link.addEventListener("click", function () {
                mobileMenu.classList.remove("active");
            });
        });

        document.addEventListener("click", function (event) {

            if (
                !mobileMenu.contains(event.target) &&
                !mobileMenuBtn.contains(event.target)
            ) {
                mobileMenu.classList.remove("active");
            }

        });
    }


    /* =====================================================
       FLASH MESSAGE AUTO CLOSE
       ===================================================== */

    const flashMessages = document.querySelectorAll(".flash-message");

    flashMessages.forEach(function (message) {

        setTimeout(function () {

            message.style.opacity = "0";
            message.style.transform = "translateY(-10px)";

            setTimeout(function () {
                message.remove();
            }, 500);

        }, 5000);

    });


    /* =====================================================
       SMOOTH SCROLL
       ===================================================== */

    const anchorLinks = document.querySelectorAll('a[href^="#"]');

    anchorLinks.forEach(function (link) {

        link.addEventListener("click", function (event) {

            const targetId = this.getAttribute("href");

            if (
                targetId &&
                targetId !== "#" &&
                document.querySelector(targetId)
            ) {
                event.preventDefault();

                document.querySelector(targetId).scrollIntoView({
                    behavior: "smooth"
                });
            }

        });

    });


    /* =====================================================
       NAVBAR SHADOW ON SCROLL
       ===================================================== */

    const navbar = document.querySelector(".navbar");

    if (navbar) {

        window.addEventListener("scroll", function () {

            if (window.scrollY > 20) {
                navbar.classList.add("scrolled");
            } else {
                navbar.classList.remove("scrolled");
            }

        });

    }


    /* =====================================================
       FORM SUBMIT BUTTON
       ===================================================== */

    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function () {

            const submitButton = form.querySelector(
                'button[type="submit"], input[type="submit"]'
            );

            if (submitButton) {

                submitButton.disabled = true;

                if (submitButton.tagName === "BUTTON") {
                    submitButton.innerHTML = "Please wait...";
                } else {
                    submitButton.value = "Please wait...";
                }

            }

        });

    });


    /* =====================================================
       CURRENT YEAR
       ===================================================== */

    const yearElements = document.querySelectorAll("[data-current-year]");

    yearElements.forEach(function (element) {
        element.textContent = new Date().getFullYear();
    });


    /* =====================================================
       PHONE NUMBER VALIDATION
       ===================================================== */

    const phoneInputs = document.querySelectorAll(
        'input[name="phone"], input[name="contact_number"]'
    );

    phoneInputs.forEach(function (input) {

        input.setAttribute("maxlength", "10");
        input.setAttribute("inputmode", "numeric");

        input.addEventListener("input", function () {

            this.value = this.value.replace(/\D/g, "");

            if (this.value.length > 10) {
                this.value = this.value.substring(0, 10);
            }

        });

    });


    /* =====================================================
       GPS LOCATION
       ===================================================== */

    function getLocationFields() {

        const latitude = document.querySelector(
            'input[name="latitude"]'
        );

        const longitude = document.querySelector(
            'input[name="longitude"]'
        );

        let location = document.querySelector(
            'input[name="location"]'
        );

        const deliveryLocation = document.querySelector(
            'input[name="delivery_location"]'
        );

        if (!location && deliveryLocation) {
            location = deliveryLocation;
        }

        return {
            latitude: latitude,
            longitude: longitude,
            location: location
        };
    }


    /* =====================================================
       GET GPS + CONVERT TO READABLE LOCATION
       ===================================================== */

    async function getGPSLocation() {

        const fields = getLocationFields();

        if (!fields.latitude || !fields.longitude) {
            alert("Location fields are not available on this page.");
            return;
        }

        if (!navigator.geolocation) {
            alert("GPS location is not supported by your browser.");
            return;
        }

        const buttons = document.querySelectorAll(
            "#getLocationBtn, #getLocation, .gps-btn, [data-gps]"
        );

        buttons.forEach(function (button) {
            button.disabled = true;
            button.dataset.originalText = button.innerHTML;
            button.innerHTML = "📍 Getting location...";
        });

        navigator.geolocation.getCurrentPosition(

            async function (position) {

                const latitude = position.coords.latitude;
                const longitude = position.coords.longitude;

                fields.latitude.value = latitude;
                fields.longitude.value = longitude;

                try {

                    /*
                     * Flask will convert the GPS coordinates
                     * into a readable address.
                     */

                    const response = await fetch(
                        `/reverse-geocode?lat=${encodeURIComponent(latitude)}&lon=${encodeURIComponent(longitude)}`
                    );

                    if (!response.ok) {
                        throw new Error("Location service unavailable");
                    }

                    const data = await response.json();

                    if (data.address && fields.location) {

                        fields.location.value = data.address;

                    } else if (data.display_name && fields.location) {

                        fields.location.value = data.display_name;

                    } else if (fields.location) {

                        fields.location.value =
                            "Location selected using GPS";

                    }

                } catch (error) {

                    console.error(
                        "Reverse geocoding error:",
                        error
                    );

                    if (fields.location) {

                        fields.location.value =
                            "Location selected using GPS";

                    }

                }

                buttons.forEach(function (button) {
                    button.disabled = false;

                    if (button.dataset.originalText) {
                        button.innerHTML =
                            button.dataset.originalText;
                    }
                });

            },

            function (error) {

                console.error("GPS Error:", error);

                let message =
                    "Unable to get your location.";

                if (error.code === 1) {
                    message =
                        "Location permission was denied. Please allow location access in your browser.";
                } else if (error.code === 2) {
                    message =
                        "Your location could not be determined.";
                } else if (error.code === 3) {
                    message =
                        "Location request timed out. Please try again.";
                }

                alert(message);

                buttons.forEach(function (button) {

                    button.disabled = false;

                    if (button.dataset.originalText) {
                        button.innerHTML =
                            button.dataset.originalText;
                    }

                });

            },

            {
                enableHighAccuracy: true,
                timeout: 15000,
                maximumAge: 0
            }

        );
    }


    /* =====================================================
       GPS BUTTONS
       ===================================================== */

    const gpsButtons = document.querySelectorAll(
        "#getLocationBtn, #getLocation, .gps-btn, [data-gps]"
    );

    gpsButtons.forEach(function (button) {

        button.addEventListener("click", function (event) {

            event.preventDefault();

            getGPSLocation();

        });

    });


    /* =====================================================
       PREVENT INVALID PHONE SUBMISSION
       ===================================================== */

    const phoneForms = document.querySelectorAll("form");

    phoneForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const phones = form.querySelectorAll(
                'input[name="phone"], input[name="contact_number"]'
            );

            let invalidPhone = false;

            phones.forEach(function (phone) {

                if (
                    phone.value.trim() !== "" &&
                    !/^\d{10}$/.test(phone.value.trim())
                ) {
                    invalidPhone = true;
                }

            });

            if (invalidPhone) {

                event.preventDefault();

                alert(
                    "Please enter a valid 10-digit phone number."
                );

                phones.forEach(function (phone) {

                    if (
                        phone.value.trim() !== "" &&
                        !/^\d{10}$/.test(phone.value.trim())
                    ) {
                        phone.focus();
                    }

                });

            }

        });

    });

});