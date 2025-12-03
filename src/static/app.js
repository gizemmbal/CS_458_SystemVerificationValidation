let map;
let marker;


function showOutput(msg, color = "black") {
    const output = document.getElementById("output");
    output.innerHTML = `<span style="color:${color}; font-weight:bold;">${msg}</span>`;
}

function googleMapsLoadError() {
    console.error("Google Maps failed to load.");

    // Fade
    const fade = document.getElementById("map-fade");
    fade.classList.add("show");

    // Grayscale
    const mapDiv = document.getElementById("map");
    mapDiv.style.filter = "grayscale(100%)";
    mapDiv.style.opacity = "0.4";

    // Kırmızı overlay
    const overlay = document.getElementById("map-overlay");
    overlay.classList.remove("hidden");
    overlay.classList.add("show");

    // Text error
    const err = document.getElementById("map-error");
    err.innerHTML = "⚠ Google Maps failed to load. Please check API KEY or Cloud settings.";
    err.classList.remove("hidden");
}


function initMap() {
    try {
        map = new google.maps.Map(document.getElementById("map"), {
            zoom: 3,
            center: { lat: 0, lng: 0 }
        });

        // Grafik hatalarını kapat
        document.getElementById("map-fade").classList.remove("show");
        document.getElementById("map-overlay").classList.add("hidden");
        document.getElementById("map-error").classList.add("hidden");

        document.getElementById("map").style.filter = "none";
        document.getElementById("map").style.opacity = "1";

        // Harita başarılı yüklenince otomatik konum al
        autoLocateUser();

    } catch (e) {
        googleMapsLoadError();
    }
}

function getInputValues() {
    return {
        lat: parseFloat(document.getElementById("lat").value),
        lon: parseFloat(document.getElementById("lon").value)
    };
}


async function showCountry() {
    const { lat, lon } = getInputValues();

    const res = await fetch(`/api/get-country?lat=${lat}&lon=${lon}`);
    const data = await res.json();

    if (!res.ok) {
        showOutput(data.error || "Unknown error occurred.", "red");
        return;
    }

    if (!data.country) {
        showOutput("No country found for the given coordinates.", "red");
        return;
    }

    showOutput(`Country: ${data.country}`);
    updateMap(lat, lon);
}


async function distanceNorthPole() {
    const { lat, lon } = getInputValues();

    const res = await fetch(`/api/distance-to-north-pole?lat=${lat}&lon=${lon}`);
    const data = await res.json();

    if (!res.ok) {
        showOutput(data.error, "red");
        return;
    }

    showOutput(`Distance to North Pole: ${data.distance_km.toFixed(2)} km`);
}


async function distanceMoon() {
    const { lat, lon } = getInputValues();

    const res = await fetch(`/api/distance-to-moon-core?lat=${lat}&lon=${lon}`);
    const data = await res.json();

    if (!res.ok) {
        showOutput(data.error, "red");
        return;
    }

    showOutput(`Distance to Moon Core: ${data.distance_km.toFixed(2)} km`);
}


function getGPS() {
    if (!navigator.geolocation) {
        showOutput("Geolocation not supported.", "red");
        return;
    }

    navigator.geolocation.getCurrentPosition(
        (pos) => {
            const lat = pos.coords.latitude;
            const lon = pos.coords.longitude;

            document.getElementById("lat").value = lat;
            document.getElementById("lon").value = lon;

            updateMap(lat, lon);
        },
        () => {
            showOutput("GPS Error: Unable to get location.", "red");
        }
    );
}


function autoLocateUser() {
    if (!navigator.geolocation) {
        showOutput("Geolocation not supported.", "red");
        return;
    }

    navigator.geolocation.getCurrentPosition(
        (pos) => {
            const lat = pos.coords.latitude;
            const lon = pos.coords.longitude;

            document.getElementById("lat").value = lat;
            document.getElementById("lon").value = lon;

            updateMap(lat, lon);
        },
        () => showOutput("Could not get your location automatically.", "red")
    );
}


function updateMap(lat, lon) {
    if (!map) return;

    const position = { lat: parseFloat(lat), lng: parseFloat(lon) };

    map.setCenter(position);
    map.setZoom(12);

    if (!marker) {
        marker = new google.maps.Marker({
            position,
            map
        });
    } else {
        marker.setPosition(position);
    }
}


function clearForm() {
    document.getElementById("lat").value = "";
    document.getElementById("lon").value = "";
    showOutput("");

    if (marker) {
        marker.setMap(null);
        marker = null;
    }
}
