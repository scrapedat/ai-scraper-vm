# 🚀 RunPod Deployment Guide - AI Scraper VM

## 📦 Docker Images for RunPod

### 1. AI Scraper VM (This System)
```bash
# Our built image
docker save ai-scraper-browser-vm > ai-scraper-vm.tar
# Upload to RunPod or Docker Hub
```

### 2. FrankensteinDB (Separate Container)
```bash
# Build FrankensteinDB container
git clone [frankenstein-repo]
docker build -t frankenstein-db .
```

### 3. Dashboard UI (Your Next Build)
```bash
# Next.js dashboard
docker build -t ai-scraper-dashboard .
```

## 🏗️ RunPod Architecture

### Container 1: AI Scraper VM
```yaml
Image: ai-scraper-browser-vm:latest
Ports: 
  - 8000:8000    # Orchestrator API
  - 1883:1883    # MQTT Broker
  - 9001:9001    # MQTT WebSocket
Resources:
  - CPU: 4-8 cores
  - RAM: 8-16GB
  - GPU: Optional (for AI models)
```

### Container 2: FrankensteinDB
```yaml
Image: frankenstein-db:latest
Ports:
  - 5432:5432    # PostgreSQL
  - 6379:6379    # Redis
  - 3000:3000    # DB API
Volumes:
  - /data/frankenstein:/var/lib/postgresql/data
```

### Container 3: Dashboard UI
```yaml
Image: ai-scraper-dashboard:latest
Ports:
  - 80:3000      # Web Interface
Environment:
  - SCRAPER_API=http://ai-scraper-vm:8000
  - DB_API=http://frankenstein-db:3000
```

## 🤖 Dashboard AI Command System

Your dashboard will need these API integrations:

### 1. Natural Language → Scraper Commands
```javascript
// User says: "Get all Nike shoe prices from Zappos"
const userRequest = "Get all Nike shoe prices from Zappos";

// Dashboard AI converts to:
const scraperTask = {
  url: "https://zappos.com",
  search_query: "Nike shoes",
  selectors: {
    product_name: ".product-name",
    price: ".price",
    image: ".product-image img",
    rating: ".rating-stars"
  },
  filters: {
    brand: "Nike",
    category: "shoes"
  },
  ai_extraction: true
};

// Send to scraper
const result = await fetch('http://ai-scraper-vm:8000/api/scrape', {
  method: 'POST',
  body: JSON.stringify(scraperTask)
});
```

### 2. Scraper Control Commands
```javascript
// Dashboard → Scraper VM API
const scraperAPI = {
  // Create browser session
  createSession: async (config) => {
    return await fetch('/api/vm/create', {
      method: 'POST',
      body: JSON.stringify({
        extension: 'ai-scraper-extension',
        stealth: true,
        headless: config.headless || false
      })
    });
  },

  // Execute scraping task
  scrape: async (vmId, task) => {
    return await fetch(`/api/vm/${vmId}/command`, {
      method: 'POST',
      body: JSON.stringify({
        action: 'scrape',
        ...task
      })
    });
  },

  // Get results
  getResults: async (taskId) => {
    return await fetch(`/api/tasks/${taskId}/results`);
  }
};
```

### 3. Database Integration
```javascript
// Dashboard → FrankensteinDB API
const dbAPI = {
  // Store scraping results
  storeData: async (data) => {
    return await fetch('http://frankenstein-db:3000/api/store', {
      method: 'POST',
      body: JSON.stringify({
        source: data.url,
        timestamp: new Date(),
        data: data.results,
        user_id: data.user_id
      })
    });
  },

  // Query user's data
  queryData: async (userId, query) => {
    return await fetch(`http://frankenstein-db:3000/api/query`, {
      method: 'POST',
      body: JSON.stringify({
        user_id: userId,
        query: query
      })
    });
  }
};
```

## 🎯 User Flow Example

### 1. User Input (Dashboard)
```
User: "I want to track iPhone prices on Best Buy and Amazon weekly"
```

### 2. Dashboard AI Processing
```javascript
const aiCommand = {
  intent: "price_tracking",
  products: ["iPhone"],
  sources: ["bestbuy.com", "amazon.com"],
  frequency: "weekly",
  schedule: "every_monday_9am"
};

// Create recurring scraping job
const job = await scheduleRecurringScrape(aiCommand);
```

### 3. Scraper Execution (Our VM)
```javascript
// VM receives task
const task = {
  urls: ["https://bestbuy.com/site/iphone", "https://amazon.com/iphone"],
  selectors: {
    name: "h1.product-title",
    price: ".price-current",
    availability: ".availability"
  }
};

// Execute with stealth browsers
const results = await scraperVM.execute(task);
```

### 4. Data Storage (FrankensteinDB)
```javascript
// Store results with user association
await frankensteinDB.store({
  user_id: "user_123",
  product: "iPhone",
  price_history: results.prices,
  sources: results.sources,
  timestamp: Date.now()
});
```

### 5. User Notification (Dashboard)
```javascript
// Show results to user
const dashboard = {
  notification: "iPhone prices updated! 3 new price changes found.",
  data_visualization: priceChart(results),
  export_options: ["CSV", "JSON", "PDF"],
  alerts: priceAlerts(results)
};
```

## 💡 RunPod Deployment Steps

### 1. Upload Docker Images
```bash
# Save our image
docker save ai-scraper-browser-vm > ai-scraper-vm.tar

# Upload to RunPod or push to Docker Hub
docker tag ai-scraper-browser-vm your-dockerhub/ai-scraper-vm
docker push your-dockerhub/ai-scraper-vm
```

### 2. Deploy Containers
```yaml
# RunPod pod configuration
containers:
  - name: ai-scraper-vm
    image: your-dockerhub/ai-scraper-vm
    ports: [8000, 1883, 9001]
    
  - name: frankenstein-db
    image: your-dockerhub/frankenstein-db
    ports: [5432, 6379, 3000]
    
  - name: dashboard
    image: your-dockerhub/ai-scraper-dashboard
    ports: [80]
```

### 3. Network Configuration
```bash
# Create internal network
docker network create ai-scraper-network

# Connect all containers
docker run --network ai-scraper-network ai-scraper-vm
docker run --network ai-scraper-network frankenstein-db
docker run --network ai-scraper-network dashboard
```

## 🔑 Key Integration Points

### Dashboard → Scraper Communication
```javascript
// WebSocket for real-time updates
const ws = new WebSocket('ws://ai-scraper-vm:9001');
ws.onmessage = (event) => {
  const update = JSON.parse(event.data);
  updateScrapingProgress(update);
};
```

### Dashboard → Database Queries
```javascript
// AI-powered data queries
const query = "Show me all product prices that dropped by more than 20% this week";
const results = await frankensteinDB.aiQuery(query, userId);
```

### Multi-User Isolation
```javascript
// Each user gets isolated browser VMs
const userVM = await scraperOrchestrator.createUserSession({
  userId: user.id,
  tier: user.subscription_tier,
  resource_limits: user.limits
});
```

---

**🎯 Your vision is perfect!** The dashboard becomes the AI brain that:
1. **Understands** user natural language
2. **Translates** to scraper commands
3. **Orchestrates** browser VMs
4. **Stores** data in FrankensteinDB
5. **Presents** results to users

Ready to deploy on RunPod! 🚀