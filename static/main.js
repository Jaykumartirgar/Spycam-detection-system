// Start detection
function startDetection(){
fetch('/start_detection')
.then(res => res.json())
.then(data => console.log(data));
}

// Stop detection
function stopDetection(){
fetch('/stop_detection')
.then(res => res.json())
.then(data => console.log(data));
}

// Update dashboard data
function updateDashboard(){

fetch('/get_count')
.then(res => res.json())
.then(data => {

document.getElementById("cameraCount").innerText = data.count;

});

}

// refresh every 3 seconds
setInterval(updateDashboard,3000);