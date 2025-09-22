# 🔄 MQTT Communication Architecture
# Dashboard ↔ Scraper ↔ DB via MQTT Pub/Sub

## 🎯 **Why MQTT is Perfect for This**

✅ **Real-time Communication**: Instant updates between all components
✅ **Lightweight Protocol**: Perfect for local dashboard apps
✅ **Reliable Delivery**: QoS levels ensure message delivery
✅ **Scalable**: Handle thousands of concurrent scrapers
✅ **Secure**: TLS encryption + authentication
✅ **Offline Resilience**: Messages persist when components restart

## 🏗️ **Complete MQTT Architecture**

```
┌─────────────────────────────────────────────────────────────────┐
│                    MQTT BROKER (Central Hub)                   │
│               mosquitto/paho running on RunPod                 │
├─────────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────┐   ┌─────────────────┐   ┌──────────────┐  │
│  │   LOCAL         │   │   AI SCRAPER    │   │ FRANKENSTEIN │  │
│  │   DASHBOARD     │   │      VM         │   │     DB       │  │
│  │                 │   │                 │   │              │  │
│  │ • Electron/Qt   │   │ • Browser VMs   │   │ • Data Store │  │
│  │ • MQTT Client   │   │ • Orchestrator  │   │ • Query Eng  │  │
│  │ • AI Interface  │   │ • MQTT Bridge   │   │ • MQTT Sub   │  │
│  └─────────────────┘   └─────────────────┘   └──────────────┘  │
│         │                       │                       │      │
│         ▼                       ▼                       ▼      │
│  dashboard/+/commands    scraper/+/tasks         db/+/queries   │
│  dashboard/+/responses   scraper/+/results       db/+/data      │
│  dashboard/+/status      scraper/+/status        db/+/status    │
└─────────────────────────────────────────────────────────────────┘
```

## 📡 **MQTT Topic Structure**

### 1. Dashboard Topics
```
# Outgoing Commands
dashboard/{user_id}/scraper/create_task
dashboard/{user_id}/scraper/stop_task
dashboard/{user_id}/scraper/scale_vms
dashboard/{user_id}/db/query
dashboard/{user_id}/db/export

# Incoming Responses  
dashboard/{user_id}/scraper/task_progress
dashboard/{user_id}/scraper/task_results
dashboard/{user_id}/scraper/vm_status
dashboard/{user_id}/db/query_results
dashboard/{user_id}/db/data_updates

# System Status
dashboard/{user_id}/system/health
dashboard/{user_id}/system/metrics
dashboard/{user_id}/system/alerts
```

### 2. Scraper Topics
```
# Task Management
scraper/{user_id}/tasks/new
scraper/{user_id}/tasks/{task_id}/progress
scraper/{user_id}/tasks/{task_id}/complete
scraper/{user_id}/tasks/{task_id}/error

# VM Management
scraper/{user_id}/vms/create
scraper/{user_id}/vms/{vm_id}/status
scraper/{user_id}/vms/{vm_id}/metrics
scraper/{user_id}/vms/{vm_id}/destroy

# Data Flow
scraper/{user_id}/data/extracted
scraper/{user_id}/data/processed
scraper/{user_id}/data/stored
```

### 3. Database Topics
```
# Query Operations
db/{user_id}/queries/new
db/{user_id}/queries/{query_id}/results
db/{user_id}/queries/{query_id}/status

# Data Operations
db/{user_id}/data/insert
db/{user_id}/data/update
db/{user_id}/data/delete
db/{user_id}/data/export

# Analytics
db/{user_id}/analytics/usage
db/{user_id}/analytics/trends
db/{user_id}/analytics/reports
```

## 🖥️ **Local Dashboard Implementation**

### Technology Stack Options

**Option 1: Electron + React (Recommended)**
```javascript
// Main process (Node.js + MQTT)
const mqtt = require('mqtt');
const client = mqtt.connect('mqtt://your-runpod-ip:1883');

// Dashboard MQTT Client
class DashboardMQTTClient {
  constructor(userId) {
    this.userId = userId;
    this.client = mqtt.connect('mqtt://your-runpod-ip:1883', {
      clientId: `dashboard-${userId}-${Date.now()}`,
      username: userId,
      password: 'user-api-key',
      keepalive: 60,
      clean: false // Persistent session
    });
    
    this.setupSubscriptions();
  }
  
  setupSubscriptions() {
    // Subscribe to all user-specific topics
    this.client.subscribe([
      `dashboard/${this.userId}/+/+`,
      `scraper/${this.userId}/+/+`,
      `db/${this.userId}/+/+`
    ]);
  }
  
  // Send scraping task
  async startScraping(task) {
    const message = {
      task_id: `task-${Date.now()}`,
      url: task.url,
      selectors: task.selectors,
      ai_prompt: task.description,
      timestamp: new Date().toISOString()
    };
    
    this.client.publish(
      `dashboard/${this.userId}/scraper/create_task`,
      JSON.stringify(message),
      { qos: 2, retain: false }
    );
    
    return message.task_id;
  }
  
  // Query database
  async queryData(query) {
    const message = {
      query_id: `query-${Date.now()}`,
      sql: query,
      natural_language: query,
      timestamp: new Date().toISOString()
    };
    
    this.client.publish(
      `dashboard/${this.userId}/db/query`,
      JSON.stringify(message),
      { qos: 2 }
    );
    
    return message.query_id;
  }
}
```

**Option 2: Python + PyQt/Tkinter**
```python
import paho.mqtt.client as mqtt
import json
from datetime import datetime

class DashboardMQTTClient:
    def __init__(self, user_id, broker_host):
        self.user_id = user_id
        self.client = mqtt.Client(client_id=f"dashboard-{user_id}")
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        
        # Connect to RunPod MQTT broker
        self.client.connect(broker_host, 1883, 60)
        self.client.loop_start()
    
    def on_connect(self, client, userdata, flags, rc):
        print(f"Connected to MQTT broker: {rc}")
        
        # Subscribe to user topics
        topics = [
            f"dashboard/{self.user_id}/+/+",
            f"scraper/{self.user_id}/+/+", 
            f"db/{self.user_id}/+/+"
        ]
        
        for topic in topics:
            client.subscribe(topic)
    
    def on_message(self, client, userdata, msg):
        topic_parts = msg.topic.split('/')
        component = topic_parts[2]  # scraper/db/system
        action = topic_parts[3]     # task_progress/query_results/etc
        
        data = json.loads(msg.payload.decode())
        
        # Route to appropriate handler
        if component == 'scraper':
            self.handle_scraper_message(action, data)
        elif component == 'db':
            self.handle_db_message(action, data)
        elif component == 'system':
            self.handle_system_message(action, data)
    
    def start_scraping(self, task):
        message = {
            'task_id': f"task-{int(datetime.now().timestamp())}",
            'url': task['url'],
            'selectors': task['selectors'],
            'ai_prompt': task['description'],
            'timestamp': datetime.now().isoformat()
        }
        
        self.client.publish(
            f"dashboard/{self.user_id}/scraper/create_task",
            json.dumps(message),
            qos=2
        )
        
        return message['task_id']
```

**Option 3: Desktop App with Tauri (Rust + Web Frontend)**
```rust
// Tauri backend with MQTT
use rumqttc::{MqttOptions, Client, QoS};
use serde_json::json;

#[tauri::command]
async fn start_scraping_task(user_id: String, task: serde_json::Value) -> Result<String, String> {
    let mut mqttoptions = MqttOptions::new("dashboard", "your-runpod-ip", 1883);
    mqttoptions.set_keep_alive(Duration::from_secs(60));
    
    let (mut client, mut connection) = Client::new(mqttoptions, 10);
    
    let task_id = format!("task-{}", chrono::Utc::now().timestamp());
    let message = json!({
        "task_id": task_id,
        "url": task["url"],
        "selectors": task["selectors"],
        "ai_prompt": task["description"],
        "timestamp": chrono::Utc::now().to_rfc3339()
    });
    
    client.publish(
        format!("dashboard/{}/scraper/create_task", user_id),
        QoS::ExactlyOnce,
        false,
        message.to_string()
    ).await.map_err(|e| e.to_string())?;
    
    Ok(task_id)
}
```

## 🔒 **Security & Authentication**

### MQTT Security
```javascript
// Secure connection with TLS
const client = mqtt.connect('mqtts://your-runpod-ip:8883', {
  ca: fs.readFileSync('ca-cert.pem'),
  cert: fs.readFileSync('client-cert.pem'),
  key: fs.readFileSync('client-key.pem'),
  rejectUnauthorized: true
});

// User authentication
const authMessage = {
  user_id: 'user_123',
  api_key: 'sk-abc123...',
  session_token: 'jwt-token...',
  permissions: ['scraping', 'data_query', 'vm_control']
};
```

### Message Encryption
```javascript
const crypto = require('crypto');

function encryptMessage(message, userKey) {
  const cipher = crypto.createCipher('aes-256-cbc', userKey);
  let encrypted = cipher.update(JSON.stringify(message), 'utf8', 'hex');
  encrypted += cipher.final('hex');
  return encrypted;
}

function decryptMessage(encryptedMessage, userKey) {
  const decipher = crypto.createDecipher('aes-256-cbc', userKey);
  let decrypted = decipher.update(encryptedMessage, 'hex', 'utf8');
  decrypted += decipher.final('utf8');
  return JSON.parse(decrypted);
}
```

## 🎯 **Communication Flow Examples**

### Example 1: User Starts Scraping
```
1. User: "Get all iPhone prices from Best Buy"
   ↓
2. Dashboard AI: Converts to structured task
   ↓
3. MQTT: dashboard/user123/scraper/create_task
   ↓
4. Scraper VM: Receives task, creates browser VM
   ↓
5. MQTT: scraper/user123/tasks/task456/progress
   ↓
6. Dashboard: Shows real-time progress
   ↓
7. MQTT: scraper/user123/data/extracted
   ↓
8. Database: Stores structured data
   ↓
9. MQTT: db/user123/data/insert
   ↓
10. Dashboard: Shows completion + results
```

### Example 2: User Queries Data
```
1. User: "Show me price trends for iPhones this month"
   ↓
2. Dashboard: dashboard/user123/db/query
   ↓
3. Database: Processes query
   ↓
4. MQTT: db/user123/queries/query789/results
   ↓
5. Dashboard: Visualizes data trends
```

## 📊 **MQTT Broker Configuration**

### RunPod mosquitto.conf
```conf
# Basic settings
port 1883
max_connections 10000
allow_anonymous false

# WebSocket support for web dashboards
listener 9001
protocol websockets

# Security
password_file /etc/mosquitto/passwd
acl_file /etc/mosquitto/acl.conf

# Persistence
persistence true
persistence_location /var/lib/mosquitto/

# Logging
log_dest file /var/log/mosquitto/mosquitto.log
log_type all

# TLS (production)
listener 8883
cafile /etc/mosquitto/certs/ca.crt
certfile /etc/mosquitto/certs/server.crt
keyfile /etc/mosquitto/certs/server.key
```

### User ACL Configuration
```conf
# Per-user topic access control
user user123
topic readwrite dashboard/user123/+/+
topic readwrite scraper/user123/+/+
topic readwrite db/user123/+/+
topic read system/global/status

user user456
topic readwrite dashboard/user456/+/+
topic readwrite scraper/user456/+/+
topic readwrite db/user456/+/+
topic read system/global/status
```

## 🚀 **Implementation Benefits**

✅ **Real-time Updates**: See scraping progress live
✅ **Offline Resilience**: Messages queue when dashboard offline
✅ **Multi-Device**: Same user can connect from multiple devices
✅ **Scalable**: Handle thousands of concurrent users
✅ **Secure**: Per-user topic isolation + TLS encryption
✅ **Reliable**: QoS levels ensure message delivery
✅ **Lightweight**: Perfect for desktop applications

---

**Perfect architecture choice!** MQTT gives you exactly what you need:
- **Local dashboard program** ↔ **Cloud infrastructure**
- **Real-time communication** with **reliable delivery**
- **User isolation** and **security**
- **Scalable** from 1 user to thousands

Ready to build that local dashboard with MQTT! 🎯