// the shape of one stop, as /api/stops returns it (matches the SELECT in backend/main.py)
interface Stop {
    stop_id: number;
    stop_code: string | null;
    stop_name: string;
    stop_street: string | null;
    stop_city: string | null;
    stop_platform: string | null;
    stop_floor: string | null;
    stop_lat: number;
    stop_lon: number;
    location_type: number;
    parent_station: number | null;
}

// get references to the input field, button, and result list
let searchInput = document.getElementById("searchInput") as HTMLInputElement;
let searchButton = document.getElementById("searchButton") as HTMLButtonElement;
let stopsResultList = document.getElementById("stopsResultList") as HTMLUListElement;

// Initialize the map and set its view to a specific location and zoom level:
const map = L.map("map").setView([31.8, 34.9], 9); // Centered on Israel

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "© OpenStreetMap contributors"
}).addTo(map);

const markers = L.featureGroup().addTo(map);
new ResizeObserver(() => map.invalidateSize()).observe(document.getElementById("map") as HTMLElement);

function showOnMap(stopsToShow: Stop[]): void {
    markers.clearLayers();  // remove the previous search's markers
    if (stopsToShow.length === 0) {
        return;
    }
    for (const stop of stopsToShow) {
        const marker = L.marker([stop.stop_lat, stop.stop_lon]).addTo(markers);
    }
    map.fitBounds(markers.getBounds(), { maxZoom: 16, padding: [13, 13] });   // zoom to fit all markers
}


// Listen for input changes in the search field
searchInput.addEventListener("input", function() {
    // Enable the search button if there is text in the input field
    searchButton.disabled = this.value.trim() === "";
});

async function searchHandler(): Promise<void> { // Handle the search button click event
    const text = searchInput.value;
    const results = await searchStops(text);
    displayStops(results);
    showOnMap(results);
}
searchButton.addEventListener("click", searchHandler);

async function searchStops(searchedText: string): Promise<Stop[]> { // Search for stops based on the searched text
    const query = searchedText.trim()
    if (query === "") {
        return [];
    }
    const response = await fetch("/api/stops?q=" + encodeURIComponent(query));
    return await response.json();
};

function displayStops(stopsToShow: Stop[]): void { // Display the search results in the result list
    stopsResultList.textContent = ""; // Clear previous results
    if (stopsToShow.length === 0) {
        const li = document.createElement("li");
        li.textContent = "לא נמצאו תחנות תואמות";
        stopsResultList.appendChild(li);
        return;
    }
    for (const stop of stopsToShow) {
        const li = document.createElement("li");
        li.textContent = stop.stop_name + " - " + stop.stop_code + " - " + stop.stop_street + " - " + stop.stop_city + " - " + stop.stop_platform + " - " + stop.stop_floor;
        stopsResultList.appendChild(li);
    }
}

const tabs = document.querySelectorAll('.tab'); // tabs actions
tabs.forEach(tab => {
  tab.addEventListener('click', () => {
    tabs.forEach(t => t.classList.remove('active')); // deselect all tabs
    tab.classList.add('active');                     // select the clicked tab
  });
});