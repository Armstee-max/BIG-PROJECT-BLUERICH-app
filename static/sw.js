
self.addEventListener("push", function(event) {
    if (!event.data) {
        return;
    }

    const data = event.data.json();

    const options = {
        body: data.body,
        icon: "/static/images/bluerich logo.png",
        badge: "/static/images/bluerich logo.png",
        data: {
            url: data.url || "/"
        }
    };

    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});


self.addEventListener("notificationclick", function(event) {
    event.notification.close();

    const url = new URL(
        event.notification.data.url || "/",
        self.location.origin
    );

    if (url.origin !== self.location.origin) {
        return;
    }

    event.waitUntil(
        clients.openWindow(url.href)
    );
});

