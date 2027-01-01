const API_BASE_URL = '/api'

async function request(endpoint, options = {}) {
  const response = await fetch(
    `${API_BASE_URL}${endpoint}`,
    options
  )

  if (!response.ok) {
    throw new Error(
      `API request failed: ${response.status}`
    )
  }

  return response.json()
}

export const api = {

  // System
  getHealth() {
    return request('/health')
  },

  // Devices
  getDevices() {
    return request('/devices')
  },

  // Sensors
  getSensors(deviceId) {
    return request(
      `/devices/${deviceId}/sensors`
    )
  },

  // Latest readings
  getLatestReadings(deviceId) {
    return request(
      `/devices/${deviceId}/latest`
    )
  },

  // Historical readings
  getReadings(sensorId, limit = 100) {
    return request(
      `/sensors/${sensorId}/readings?limit=${limit}`
    )
  },

  // Alerts
  getAlerts(filters = {}) {
    const params = new URLSearchParams()

    for (const [key, value] of Object.entries(filters)) {
      if (
        value !== undefined &&
        value !== null &&
        value !== ''
      ) {
        params.set(key, value)
      }
    }

    const query = params.toString()

    return request(
      query ? `/alerts?${query}` : '/alerts'
    )
  },

  // Alert statistics
  getAlertSummary() {
    return request('/alerts/summary')
  },

  // Single alert
  getAlert(alertId) {
    return request(`/alerts/${alertId}`)
  },

  // Resolve alert
  resolveAlert(alertId) {
    return request(
      `/alerts/${alertId}/resolve`,
      {
        method: 'PATCH'
      }
    )
  },
 
  activateAnomaly(data) {
    return request('/simulation/activate', {
        method: 'POST',
        headers: {
        'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    })
  }
}

