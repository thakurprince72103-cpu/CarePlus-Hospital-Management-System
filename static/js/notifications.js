
document.addEventListener("DOMContentLoaded", function () {

    const protocol = window.location.protocol === "https:" ? "wss://" : "ws://";

    const socket = new WebSocket(
        protocol + window.location.host + "/ws/notifications/"
    );

    socket.onopen = function () {
        console.log("Notification WebSocket Connected!");
    };

    socket.onmessage = function (event) {

        const data = JSON.parse(event.data);
        console.log("Notification Data:", data);
      

        // Update notification count
        const countElement = document.getElementById("notification-count");

        if (countElement) {
            let count = parseInt(countElement.textContent) || 0;
            countElement.textContent = count + 1;
            countElement.style.display = "inline";
        }

        // Create clickable notification
        const toast = document.createElement(
            data.link ? "a" : "div"
        );

        if (data.link) {
    toast.style.cursor = "pointer";

    toast.addEventListener("click", function () {
        window.location.href = data.link;
    });
}

        const heading = document.createElement("strong");
        heading.textContent = "🔔 " + data.title;

        const message = document.createElement("p");
        message.textContent = data.message;

        const small = document.createElement("small");
        small.textContent = "Click to view details";
        toast.onclick = function (event) {
    event.preventDefault();

    if (data.link) {
        window.location.assign(data.link);
    }
};

        toast.appendChild(heading);
        toast.appendChild(message);
        toast.appendChild(small);

        toast.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: white;
            color: #263445;
            padding: 18px;
            width: 320px;
            border-left: 5px solid #2878b5;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
            z-index: 99999;
            text-decoration: none;
            cursor: pointer;
            display: block;
        `;

        document.body.appendChild(toast);

        setTimeout(function () {
            toast.remove();
        }, 5000);
    };

    socket.onclose = function () {
        console.log("Notification WebSocket Disconnected!");
    };

    socket.onerror = function (error) {
        console.log("Notification WebSocket Error:", error);
    };

});
