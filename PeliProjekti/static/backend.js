
// UI update functio laitetaan jokaisen funktion loppuun joka tarvitsee päivittää pelin tilannetta eli vaikka move collectitem rest/lepää joten kimi muista laittaa ne sinne 
function updateUI(data) {
    document.getElementById("player-info").textContent = `${data.name} (Ikä: ${data.age})`;
    document.getElementById("energy").textContent = `Energia: ${data.energia} / 100`;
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

    if (data.game_over) {
        document.getElementById("game-screen").style.display = "none";
        document.getElementById("end-screen").style.display = "block";
        document.getElementById("end-message").textContent = data.message;
    }
}