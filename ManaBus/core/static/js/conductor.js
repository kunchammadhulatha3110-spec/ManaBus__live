// static/js/conductor.js
// Conductor map + location poster
(function () {
  // helper to read CSRF cookie (Django default name 'csrftoken')
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        // Does this cookie string begin with the name we want?
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  const cfg = window.CONDUCTOR_CONFIG || {};
  if (!cfg.controlledBus) {
    // nothing to do
    return;
  }

  const busId = cfg.controlledBus;
  let lat = Number(cfg.busLat) || 17.385044;
  let lng = Number(cfg.busLng) || 78.486671;

  // Initialize Leaflet map
  const map = L.map('map').setView([lat, lng], 13);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '© OpenStreetMap contributors'
  }).addTo(map);

  // marker icon: simple default or add a bus icon in static/icons/bus.png
  let busIcon;
  try {
    busIcon = L.icon({
      iconUrl: '/static/assets/bus.png',
      iconSize: [36, 36],
      iconAnchor: [18, 18]
    });
  } catch (e) {
    busIcon = null;
  }

  const marker = L.marker([lat, lng], {icon: busIcon, draggable: true}).addTo(map)
    .bindPopup("🚌 Bus " + busId).openPopup();

  // update displayed coords
  function setDebug(latVal, lngVal) {
    const a = document.getElementById('curr-lat');
    const b = document.getElementById('curr-lng');
    if (a) a.innerText = (latVal || '').toFixed ? latVal.toFixed(6) : latVal;
    if (b) b.innerText = (lngVal || '').toFixed ? lngVal.toFixed(6) : lngVal;
  }
  setDebug(lat, lng);

  // POST updated location to server
  function postLocation(newLat, newLng) {
    const csrftoken = getCookie('csrftoken');
    const formData = new URLSearchParams();
    formData.append('bus_id', busId);
    formData.append('lat', newLat);
    formData.append('lng', newLng);

    fetch(cfg.updateUrl, {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrftoken,
        'Content-Type': 'application/x-www-form-urlencoded'
      },
      body: formData.toString(),
      credentials: 'same-origin'
    }).then(r => r.json())
      .then(data => {
        if (data.ok) {
          // success
          setDebug(newLat, newLng);
        } else {
          console.error('update error', data);
        }
      }).catch(err => console.error('network error', err));
  }

  // when marker dragging ends -> send update
  marker.on('dragend', function (ev) {
    const latlng = marker.getLatLng();
    map.panTo(latlng);
    postLocation(latlng.lat, latlng.lng);
  });

  // also allow click on map to move the bus there
  map.on('click', function (e) {
    marker.setLatLng(e.latlng);
    map.panTo(e.latlng);
    postLocation(e.latlng.lat, e.latlng.lng);
  });

  // center button
  const centerBtn = document.getElementById('center-btn');
  if (centerBtn) {
    centerBtn.addEventListener('click', function () {
      map.panTo(marker.getLatLng());
    });
  }

  // Optional: poll server every 6s and update marker if someone else moves it (keeps UI consistent)
  setInterval(() => {
    fetch(cfg.busLocationUrl(busId), { credentials: 'same-origin' })
      .then(r => r.json())
      .then(data => {
        if (data.lat && data.lng) {
          const dlat = Number(data.lat), dlng = Number(data.lng);
          // only update if different by > small epsilon
          const cur = marker.getLatLng();
          if (Math.abs(cur.lat - dlat) > 0.00001 || Math.abs(cur.lng - dlng) > 0.00001) {
            marker.setLatLng([dlat, dlng]);
          }
        }
      })
      .catch(err => {
        // ignore fetch errors
      });
  }, 6000);

})();
