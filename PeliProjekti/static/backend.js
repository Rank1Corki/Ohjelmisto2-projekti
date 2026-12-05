const startForm = document.getElementById("start-form");
const nameInput = document.getElementById("player-name");
const ageInput = document.getElementById("player-age");
const loadBtn = document.getElementById("btn-load-game");
const startError = document.getElementById("start-error");
const viewStart = document.getElementById("view-start");
const gameScreen = document.getElementById("game-screen");

startForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    startError.textContent = "";

    const name = nameInput.value.trim();
    const age = parseInt(ageInput.value, 10);

    try {
        const response = await fetch("/api/start", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, age })
        });

        const data = await response.json();

        if (!response.ok) {
            startError.textContent = data.error || "Epäonnistui.";
            return;
        }

        viewStart.style.display = "none";
        gameScreen.style.display = "block";
        updateUI(data);

    } catch (err) {
        startError.textContent = "Yhteysvirhe.";
        console.error(err);
    }
});

loadBtn.addEventListener("click", async () => {
    startError.textContent = "";

    try {
        const response = await fetch("/api/load", { method: "POST" });
        const data = await response.json();

        if (!response.ok) {
            startError.textContent = data.error || "Tallennusta ei löytynyt.";
            return;
        }

        viewStart.style.display = "none";
        gameScreen.style.display = "block";
        updateUI(data);

    } catch (err) {
        startError.textContent = "Yhteysvirhe palvelimeen.";
        console.error(err);
    }
});

// UI update functio laitetaan jokaisen funktion loppuun joka tarvitsee päivittää pelin tilannetta eli vaikka move collectitem rest/lepää joten kimi muista laittaa ne sinne 
function updateUI(data) {
    document.getElementById("player-info").textContent = `${data.name} (Ikä: ${data.age})`;
    document.getElementById("energy").textContent = `${data.energia} / 100`;
    document.getElementById("coords").textContent = `X: ${data.x} | Y: ${data.y} | Syvyys: ${data.syvyys}`;


    document.getElementById("room-name").textContent = data.room_name;
    document.getElementById("message").textContent = data.message;
    document.getElementById("map-view").textContent = data.map_view;


    const collectBtn = document.getElementById("btn-collect");
    if (data.room_item) {
        collectBtn.textContent = `Poimi: ${data.room_item}`;
        collectBtn.style.display = "block";
    } else {
        collectBtn.style.display = "none";
    }

    document.querySelectorAll(".dir-btn").forEach(btn => {
        const dir = btn.dataset.dir; 
        if (data.exits.includes(dir)) {
            btn.textContent = `Liiku: ${dir}`;
            btn.classList.add("open-tunnel");
        } else {
            btn.textContent = `Kaiva: ${dir} (-10)`;
            btn.classList.remove("open-tunnel");
        }
    });

    const campPanel = document.getElementById("base-camp-panel");
    campPanel.style.display = data.is_base_camp ? "block" : "none";

    document.getElementById("total-weight").textContent = `Paino: ${data.total_weight} kg`;
    const invList = document.getElementById("inventory-list");
    invList.innerHTML = "";

    if (data.inventory.length === 0) {
        invList.innerHTML = "<li>Reppu on tyhjä.</li>";
    } else {
        data.inventory.forEach(item => {
            const li = document.createElement("li");
            li.textContent = `${item.name} (${item.weight} kg)`;
            invList.appendChild(li);
        });
    }

    const mapView = document.getElementById("map-view");

    
    let centerSprite = "Empty_room_V1.png";
    if (data.is_base_camp) {
        centerSprite = "Empty_room_V2.png"; 
    } else if (data.room_item) {
        centerSprite = "Found_item_V1.png";    
    }

    let northSprite = "Empty_room_V1.png";     
    if (data.exits.includes("pohjoinen")) {
        northSprite = "Empty_room_V1.png";  
    }

    let southSprite = "Empty_room_V1.png";
    if (data.exits.includes("etela")) {
        southSprite = "Empty_room_V1.png";  
    }

    let westSprite = "Empty_room_V1.png";
    if (data.exits.includes("lansi")) {
        westSprite = "Empty_room_V1.png";   
    }

    let eastSprite = "Empty_room_V1.png";
    if (data.exits.includes("ita")) {
        eastSprite = "Empty_room_V1.png";   
    }


    mapView.innerHTML = `
        <div class="map-tile"></div>
        <div class="map-tile"><img src="/static/Sprites/${northSprite}" alt="Pohjoinen"></div>
        <div class="map-tile"></div>

        <div class="map-tile"><img src="/static/Sprites/${westSprite}" alt="Länsi"></div>
        <div class="map-tile"><img src="/static/Sprites/${centerSprite}" alt="Huone"></div>
        <div class="map-tile"><img src="/static/Sprites/${eastSprite}" alt="Itä"></div>

        <div class="map-tile"></div>
        <div class="map-tile"><img src="/static/Sprites/${southSprite}" alt="Etelä"></div>
        <div class="map-tile"></div>
    `;


    let verticalText = "";
    if (data.exits.includes("alas")) {
        verticalText += "[Reitti ALAS] ";
    }
    if (data.exits.includes("ylos")) {
        verticalText += "[Reitti YLÖS]";
    }
    document.getElementById("vertical-exits").textContent = verticalText;

    if (data.game_over) {
        document.getElementById("game-screen").style.display = "none";
        document.getElementById("end-screen").style.display = "block";
        document.getElementById("end-message").textContent = data.message;
    }
}
// Movement / Collectitem / Rest
document.querySelectorAll('.dir-btn').forEach(button => {
    button.addEventListener("click", async () => {

    try {
        const response = await fetch("/api/move", { 
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ direction: button.dataset.dir }) 
        });

        const data = await response.json();

        if (!response.ok) 
        return;

        updateUI(data);

    } catch (err) {
        console.error("Epäonnistui:", err);
    }
    });
});
const collectBtn = document.getElementById("btn-collect");
    collectBtn.addEventListener("click", async () => {

    try {
        const response = await fetch("/api/collect", { 
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
        });

        const data = await response.json();

        if (!response.ok) 
        return;

        updateUI(data);

    } catch (err) {
        console.error("Epäonnistui:", err);
    }
});
const restBtn = document.getElementById("btn-rest");
    restBtn.addEventListener("click", async () => {

    try {
        const response = await fetch("/api/rest", { 
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
        });

        const data = await response.json();

        if (!response.ok) 
        return;

        updateUI(data);

    } catch (err) {
        console.error("Epäonnistui:", err);
    }
});
const saveBtn = document.getElementById("btn-save");
    saveBtn.addEventListener("click", async () => {

    try {
        const response = await fetch("/api/save", { 
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
        });

        const data = await response.json();

        if (!response.ok) 
        return;

        updateUI(data);

    } catch (err) {
        console.error("Epäonnistui:", err);
    }
});
const endBtn = document.getElementById("btn-check-ending");
    endBtn.addEventListener("click", async () => {

    try {
        const response = await fetch("/api/check_ending", { 
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
        });

        const data = await response.json();

        if (!response.ok) 
        return;

        updateUI(data);

    } catch (err) {
        console.error("Epäonnistui:", err);
    }
});