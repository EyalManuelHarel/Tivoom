// get references to the input field, button, and result list
let searchInput = document.getElementById("searchInput");
let searchButton = document.getElementById("searchButton");
let stopsResultList = document.getElementById("stopsResultList");

// Listen for input changes in the search field
searchInput.addEventListener("input", function() {
    // Enable the search button if there is text in the input field
    searchButton.disabled = this.value.trim() === "";
});

async function searchHandler() { // Handle the search button click event
    const text = searchInput.value;
    const results = await searchStops(text);
    displayStops(results);
}
searchButton.addEventListener("click", searchHandler);

async function searchStops(searchedText) { // Search for stops based on the searched text
    const query = searchedText.trim()
    if (query === "") {
        return [];
    }
    const response = await fetch("/api/stops?q=" + encodeURIComponent(query));
    return await response.json();
};

function displayStops(stopsToShow) { // Display the search results in the result list
    stopsResultList.textContent = ""; // Clear previous results
    if (stopsToShow.length === 0) {
        const li = document.createElement("li");
        li.textContent = "לא נמצאו תחנות תואמות";
        stopsResultList.appendChild(li);
        return;
    }
    for (const stop of stopsToShow) {
        const li = document.createElement("li");
        li.textContent = stop.stop_name + " - " + stop.stop_code + ": " + stop.stop_desc;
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